const fs = require("node:fs");
const path = require("node:path");
const { PNG } = require("pngjs");
const { readPsd, writePsdBuffer } = require("ag-psd");

const [manifestFile, previewFile, outputFile, assetsDirectory] = process.argv.slice(2);
if (!manifestFile || !previewFile || !outputFile) {
  console.error("Usage: node psd.cjs manifest.json preview.png output.psd [asset-root]");
  process.exit(2);
}

const document = JSON.parse(fs.readFileSync(manifestFile, "utf8").replace(/^\uFEFF/, ""));
const sourceScale = document.source_scale ?? 2;
const root = path.resolve(assetsDirectory ?? path.dirname(manifestFile));
const composite = PNG.sync.read(fs.readFileSync(previewFile));
if (composite.width !== document.width * sourceScale || composite.height !== document.height * sourceScale) {
  throw new Error("PNG dimensions must match the manifest's physical artboard dimensions");
}

let id = 0;
let leaves = 0;
function psdLayers(entries) {
  // The manifest starts at the bottom; Photoshop lists the topmost layer first.
  return entries.slice().reverse().map(item => {
    const layer = { name: item.label, id: ++id, hidden: item.visible === false };
    if (item.children) return { ...layer, children: psdLayers(item.children), opened: false };
    leaves++;
    const asset = path.resolve(root, item.path);
    const relative = path.relative(root, asset);
    if (relative.startsWith(".." + path.sep) || path.isAbsolute(relative)) {
      throw new Error("Asset outside the design directory: " + item.key);
    }
    layer.left = item.x;
    layer.top = item.y;
    layer.imageData = PNG.sync.read(fs.readFileSync(asset));
    if (item.text) {
      const spec = item.text;
      const [r, g, b] = spec.color;
      layer.text = {
        text: spec.value,
        transform: [1, 0, 0, 1, spec.x, spec.baseline],
        style: { font: { name: spec.font }, fontSize: spec.size, fillColor: { r, g, b },
                 fauxBold: spec.fauxBold, tracking: spec.tracking },
        shapeType: "point", pointBase: [0, 0], antiAlias: "smooth",
      };
    }
    return layer;
  });
}

const { width, height } = composite;
const resolution = { horizontalResolution: 72, verticalResolution: 72,
  horizontalResolutionUnit: "PPI", verticalResolutionUnit: "PPI",
  widthUnit: "Pixels", heightUnit: "Pixels" };
const psd = { width, height, imageData: composite, imageResources: { resolutionInfo: resolution },
  artboards: { count: 1, autoExpandEnabled: false },
  children: [{ name: document.title ?? "UI", id: ++id, opened: true,
    artboard: { rect: { left: 0, top: 0, right: width, bottom: height }, backgroundType: 3 },
    children: psdLayers(document.layers) }],
};

const data = writePsdBuffer(psd, { noBackground: true });
const check = readPsd(data, { useImageData: true, skipLayerImageData: true,
  skipCompositeImageData: true, skipThumbnail: true });
function countLayers(nodes) {
  return nodes.reduce((total, layer) => total + (layer.children ? countLayers(layer.children) : 1), 0);
}
if (!check.children[0].artboard || check.width !== width || check.height !== height ||
    countLayers(check.children) !== leaves) {
  throw new Error("PSD read-back does not match the design");
}
fs.mkdirSync(path.dirname(path.resolve(outputFile)), { recursive: true });
fs.writeFileSync(outputFile, data);
console.log("PSD:", width, height, leaves, "layers");

