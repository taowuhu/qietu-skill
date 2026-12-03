"""Validate a layered UI manifest, rebuild its PNG, or write an importable Sketch file."""
import argparse
import csv
import json
from pathlib import Path
import uuid
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from PIL import Image, ImageChops


def flatten(nodes, parents_visible=True):
    for node in nodes:
        shown = parents_visible and node.get("visible", True)
        if "children" in node:
            yield from flatten(node["children"], shown)
        else:
            yield node, shown


def read_design(path, asset_root):
    document = json.loads(path.read_text(encoding="utf-8-sig"))
    scale = document.get("source_scale", 2)
    if any(not isinstance(n, int) or n < 1 for n in (document["width"], document["height"], scale)):
        raise ValueError("width, height and source_scale must be positive integers")
    document["source_scale"] = scale
    origin = (asset_root or path.parent).resolve()
    canvas_width, canvas_height = document["width"] * scale, document["height"] * scale
    images = {}
    for layer, _ in flatten(document["layers"]):
        key = layer["key"]
        if not key or key in images:
            raise ValueError(f"Duplicate or empty layer ID: {key}")
        asset = (origin / layer["path"]).resolve()
        if not asset.is_relative_to(origin):
            raise ValueError(f"Layer path leaves the asset directory: {key}")
        with Image.open(asset) as image:
            if image.format != "PNG":
                raise ValueError(f"Expected a PNG: {asset}")
            width, height = image.size
            if image.convert("RGBA").getchannel("A").getbbox() is None:
                raise ValueError(f"Fully transparent layer: {key}")
        x, y = layer["x"], layer["y"]
        if not all(isinstance(pos, int) for pos in (x, y)):
            raise ValueError(f"Physical coordinates must be integer pixels: {key}")
        if x >= canvas_width or y >= canvas_height or x + width <= 0 or y + height <= 0:
            raise ValueError(f"Layer is completely outside the canvas: {key}")
        images[key] = (asset, width, height)
    if not images:
        raise ValueError("The manifest contains no layers")
    return document, images


def assemble(document, images):
    scale = document["source_scale"]
    merged = Image.new("RGBA", (document["width"] * scale, document["height"] * scale))
    for layer, visible in flatten(document["layers"]):
        if visible:
            asset = images[layer["key"]][0]
            with Image.open(asset) as png:
                merged.alpha_composite(png.convert("RGBA"), (layer["x"], layer["y"]))
    return merged


def compose(document, images, directory, expected):
    merged = assemble(document, images)
    if expected:
        with Image.open(expected) as reference:
            target = reference.convert("RGBA")
        if merged.size != target.size:
            raise ValueError(f"Preview size differs: {merged.size} != {target.size}")
        if any(band.getbbox() for band in ImageChops.difference(merged, target).split()):
            raise ValueError("Composite pixels differ from the comparison PNG")
    directory.mkdir(parents=True, exist_ok=True)
    merged.save(directory / "preview.png", optimize=True)
    with (directory / "slice-positions.csv").open("w", encoding="utf-8-sig", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["key", "label", "path", "x", "y", "width", "height", "visible", "type", "scale"])
        for layer, visible in flatten(document["layers"]):
            _, width, height = images[layer["key"]]
            rows.writerow([layer["key"], layer["label"], layer["path"], layer["x"], layer["y"],
                           width, height, visible, "text" if layer.get("text") else "bitmap",
                           document["source_scale"]])


def uid():
    return str(uuid.uuid4()).upper()


def rectangle(x, y, width, height):
    return dict(_class="rect", constrainProportions=False, x=x, y=y, width=width, height=height)


def color(rgb):
    red, green, blue = rgb
    return dict(_class="color", red=red / 255, green=green / 255, blue=blue / 255, alpha=1)


def exports(scales):
    entries = [dict(_class="exportFormat", absoluteSize=0, fileFormat="png",
                    name="" if scale == 1 else f"@{scale:g}x", namingScheme=0,
                    scale=scale, visibleScaleType=0) for scale in scales]
    return dict(_class="exportOptions", includedLayerIds=[], layerOptions=0, shouldTrim=False,
                exportFormats=entries)


def make_layer(kind, label, dimensions, scales=(), visible=True):
    return dict(_class=kind, name=label, do_objectID=uid(), frame=rectangle(*dimensions),
                isVisible=visible, exportOptions=exports(scales), booleanOperation=-1,
                isFixedToViewport=False, isFlippedHorizontal=False, isFlippedVertical=False,
                isLocked=False, isTemplate=False, layerListExpandedType=0, nameIsFixed=True,
                resizingConstraint=63, resizingType=0, rotation=0, shouldBreakMaskChain=False)


def type_style(attributes):
    return dict(_class="style", do_objectID=uid(), startMarkerType=0, endMarkerType=0,
                miterLimit=10, windingRule=1, innerShadows=[],
                borderOptions=dict(_class="borderOptions", isEnabled=False, dashPattern=[],
                                   lineCapStyle=0, lineJoinStyle=0),
                colorControls=dict(_class="colorControls", isEnabled=False, brightness=0,
                                   contrast=1, hue=0, saturation=1),
                textStyle=dict(_class="textStyle", verticalAlignment=0, encodedAttributes=attributes))


def make_text(item, box, scale, export_scales):
    meta = item["text"]
    size = meta["size"] / scale
    x, y, width, height = box
    box_hint = meta.get("layout")
    if box_hint:
        box = tuple(box_hint[name] / scale for name in ("x", "y", "w", "h"))
    else:
        x = meta["x"] / scale
        y = meta["baseline"] / scale - size
        box = x, y, width + size / 2, max(height, size * 1.25)
    layer = make_layer("text", item["label"], box, export_scales, item.get("visible", True))
    attrs = dict(MSAttributedStringFontAttribute=dict(_class="fontDescriptor",
                 attributes=dict(name=meta["font"], size=size)),
                 MSAttributedStringColorAttribute=color(meta["color"]),
                 kerning=meta.get("kerning", 0) / scale,
                 paragraphStyle=dict(_class="paragraphStyle", alignment=0,
                                     minimumLineHeight=box[3], maximumLineHeight=box[3]))
    text = meta["value"]
    attrs_run = dict(_class="stringAttribute", location=0, length=len(text.encode("utf-16-le")) // 2,
                     attributes=attrs)
    layer.update(attributedString=dict(_class="attributedString", string=text, attributes=[attrs_run]),
                 glyphBounds=f"{{{{0, 0}}, {{{max(1, int(width))}, {max(1, int(height))}}}}}",
                 textBehaviour=0, lineSpacingBehaviour=2, style=type_style(attrs),
                 automaticallyDrawOnUnderlyingPath=False, dontSynchroniseWithSymbol=False)
    return layer


def file_ref(kind, path):
    return dict(_class="MSJSONFileReference", _ref_class=kind, _ref=path)


def sketch_layer(item, document, images, embedded, visual_page):
    scale = document["source_scale"]
    export_scales = document.get("export_scales", [1, 2])
    visible = item.get("visible", True)
    if "children" in item:
        children = [sketch_layer(child, document, images, embedded, visual_page)
                    for child in item["children"]]
        frames = [child["frame"] for child in children]
        x = min(frame["x"] for frame in frames)
        y = min(frame["y"] for frame in frames)
        width = max(frame["x"] + frame["width"] for frame in frames) - x
        height = max(frame["y"] + frame["height"] for frame in frames) - y
        for frame in frames:
            frame["x"] -= x
            frame["y"] -= y
        layer = make_layer("group", item["label"], (x, y, width, height), visible=visible)
        layer.update(layers=children, hasClickThrough=True)
        return layer
    asset, width, height = images[item["key"]]
    box = (item["x"] / scale, item["y"] / scale, width / scale, height / scale)
    if item.get("text") and not visual_page:
        return make_text(item, box, scale, export_scales)
    layer = make_layer("bitmap", item["label"], box, export_scales, visible)
    name = f"images/{layer['do_objectID']}.png"
    existing = embedded.get(asset)
    if existing is None:
        embedded[asset] = name
    else:
        name = existing
    layer.update(image=file_ref("MSImageData", name), fillReplacesImage=False,
                 intendedDPI=72 * scale, clippingMask="{{0, 0}, {1, 0}, {1, 1}, {0, 1}}")
    return layer


def make_page(document, images, embedded, visual):
    title = document.get("title", "界面")
    ruler = dict(_class="rulerData", base=0, guides=[])
    board = make_layer("artboard", title, (0, 0, document["width"], document["height"]),
                       document.get("export_scales", [1, 2]))
    board.update(layers=[sketch_layer(item, document, images, embedded, visual)
                         for item in document["layers"]], hasClickThrough=True,
                 backgroundColor=color((255, 255, 255)), hasBackgroundColor=False,
                 includeBackgroundColorInExport=False, horizontalRulerData=ruler,
                 verticalRulerData=ruler, isFlowHome=False, resizesContent=False)
    page_name = "02 视觉校对" if visual else "01 可编辑"
    page = make_layer("page", page_name, (0, 0, 0, 0))
    page.update(layers=[board], hasClickThrough=True, horizontalRulerData=ruler, verticalRulerData=ruler)
    return page


def write_sketch(document, images, output, visual):
    embedded = {}
    pages = [make_page(document, images, embedded, False)]
    if visual:
        pages.append(make_page(document, images, embedded, True))
    asset_collection = dict(_class="assetCollection", do_objectID=uid(), colorAssets=[], gradientAssets=[],
                            images=[], colors=[], gradients=[], exportPresets=[])
    payload = dict(_class="document", do_objectID=uid(), assets=asset_collection, colorSpace=0,
                   currentPageIndex=0, foreignLayerStyles=[], foreignSymbols=[], foreignTextStyles=[],
                   perDocumentLibraries=[], layerStyles=dict(_class="sharedStyleContainer", objects=[]),
                   layerTextStyles=dict(_class="sharedTextStyleContainer", objects=[]),
                   pages=[file_ref("MSImmutablePage", "pages/" + page["do_objectID"]) for page in pages])
    sketch_version = dict(commit="", appVersion="96.2", build=175268, app="com.bohemiancoding.sketch3",
                          compatibilityVersion=99, version=139, variant="NONAPPSTORE")
    summary = {page["do_objectID"]: {"name": page["name"], "artboards": {
        board["do_objectID"]: {"name": board["name"]} for board in page["layers"]}} for page in pages}
    meta = dict(sketch_version, autosaved=0, saveHistory=["NONAPPSTORE.175268"],
                created=sketch_version, pagesAndArtboards=summary)
    user = dict(document=dict(pageListHeight=100, pageListCollapsed=0))
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", ZIP_DEFLATED) as sketch:
        for name, value in [("document.json", payload), ("meta.json", meta), ("user.json", user),
                            *((f"pages/{page['do_objectID']}.json", page) for page in pages)]:
            sketch.writestr(name, json.dumps(value, ensure_ascii=False, separators=(",", ":")))
        for asset, name in embedded.items():
            sketch.write(asset, name, ZIP_STORED)
        with sketch.open("previews/preview.png", "w") as preview:
            assemble(document, images).save(preview, format="PNG")
    with ZipFile(output) as sketch:
        if sketch.testzip() is not None:
            raise ValueError("Sketch ZIP CRC verification failed")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest="command", required=True)
    for name in ("compose", "sketch"):
        options = modes.add_parser(name)
        options.add_argument("manifest", type=Path)
        options.add_argument("output", type=Path)
        options.add_argument("--assets", type=Path, help="Asset root, defaults to the manifest's folder")
        if name == "compose":
            options.add_argument("--expected", type=Path, help="Require an exact match to an approved PNG")
        else:
            options.add_argument("--visual-review", action="store_true", help="Include a second pixel-exact page")
    args = cli.parse_args()
    doc, assets = read_design(args.manifest, args.assets)
    if args.command == "compose":
        compose(doc, assets, args.output, args.expected)
    else:
        write_sketch(doc, assets, args.output, args.visual_review)
    print(f"{args.command}: {len(assets)} layers, {doc['width']}×{doc['height']} at {doc['source_scale']}x")


if __name__ == "__main__":
    main()

