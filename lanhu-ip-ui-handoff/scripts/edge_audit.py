"""List alpha-edge review candidates in a design manifest or PNG directory."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageOps

from handoff import read_design


ALPHA_PRESENT = [0] + [255] * 255


def inspect_asset(path):
    with Image.open(path) as image:
        alpha = image.convert("RGBA").getchannel("A")
    width, height = alpha.size
    mask = alpha.point(ALPHA_PRESENT)
    alpha_bounds = mask.getbbox()
    padded = ImageOps.expand(mask, 1)
    neighbors = Image.new("L", mask.size)
    for x, y in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)):
        neighbors = ImageChops.lighter(neighbors, padded.crop((x, y, x + width, y + height)))
    isolated = ImageChops.subtract(mask, neighbors)
    sides = {
        "top": (0, 0, width, 1),
        "right": (width - 1, 0, width, height),
        "bottom": (0, height - 1, width, height),
        "left": (0, 0, 1, height),
    }
    return {
        "size": [width, height],
        "alpha_bounds": alpha_bounds,
        "transparent_image": alpha_bounds is None,
        "fully_opaque": alpha.getextrema() == (255, 255),
        "isolated_pixels": isolated.histogram()[255],
        "isolated_bounds": isolated.getbbox(),
        "edge_pixels": {name: mask.crop(box).histogram()[255] for name, box in sides.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Design manifest, PNG directory, or a single PNG")
    parser.add_argument("report", type=Path)
    parser.add_argument("--assets", type=Path, help="Override the asset root for a manifest")
    args = parser.parse_args()
    source = args.source
    if args.report.suffix.lower() != '.json' or args.report.resolve() == source.resolve():
        parser.error('The output must be a separate JSON report')
    if source.is_dir():
        assets = {
            path.relative_to(source).as_posix(): path
            for path in sorted(source.rglob("*"))
            if path.is_file() and path.suffix.lower() == ".png"
        }
    elif source.suffix.lower() == ".png":
        assets = {source.name: source}
    else:
        _, records = read_design(source, args.assets)
        assets = {key: dimensions[0] for key, dimensions in records.items()}
    if not assets:
        parser.error("No PNG assets found")

    cached = {}
    report = {}
    for key, path in assets.items():
        if path not in cached:
            cached[path] = inspect_asset(path)
        report[key] = cached[path]

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Scanned {len(assets)} asset entries. Review report: {args.report}")


if __name__ == "__main__":
    main()
