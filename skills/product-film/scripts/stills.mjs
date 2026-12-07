#!/usr/bin/env node
// Render stills of a Remotion composition at chosen seconds, from one bundle and
// one browser, to check a cut like a viewer before anyone sees it.
//
// Run it FROM THE REMOTION PROJECT FOLDER (it uses that project's own
// @remotion/bundler and @remotion/renderer):
//
//   node <skill>/scripts/stills.mjs Film out/stills 0.5 3 6.2 9
//   node <skill>/scripts/stills.mjs Film out/stills 7-9/0.25          # a range, every 0.25 s
//   node <skill>/scripts/stills.mjs Film out/stills --every 0.5       # the whole film
//   options: --scale 0.5 (default)  --entry src/index.ts  --png  --props '{"mix":false}'
//
// Files are named t0007.40.jpg (seconds), so video-core's sheet.py sorts and labels them.
import { createRequire } from "node:module";
import path from "node:path";
import fs from "node:fs";
import os from "node:os";

const argv = process.argv.slice(2);
if (argv.length < 2 || argv.includes("-h") || argv.includes("--help")) {
  console.log("usage: node stills.mjs <Composition> <outDir> <seconds|a-b/step ...> [--every S] [--scale 0.5] [--entry src/index.ts] [--png] [--props JSON]");
  process.exit(argv.length < 2 ? 1 : 0);
}
const opt = (name, def) => {
  const i = argv.indexOf(name);
  if (i < 0) return def;
  const v = argv[i + 1];
  argv.splice(i, 2);
  return v;
};
const flag = (name) => {
  const i = argv.indexOf(name);
  if (i < 0) return false;
  argv.splice(i, 1);
  return true;
};
const scale = Number(opt("--scale", "0.5"));
const entry = opt("--entry", "src/index.ts");
const every = opt("--every", null);
const props = JSON.parse(opt("--props", "{}"));
const png = flag("--png");
const [id, outDir, ...specs] = argv;

const req = createRequire(path.join(process.cwd(), "package.json"));
let bundler, renderer;
try {
  bundler = req("@remotion/bundler");
  renderer = req("@remotion/renderer");
} catch {
  console.error("Run this from a Remotion project folder with @remotion/bundler and @remotion/renderer installed (npm install).");
  process.exit(1);
}
const gl = os.platform() === "darwin" ? "angle" : undefined;
const chromiumOptions = gl ? { gl } : {};

fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundler.bundle({ entryPoint: path.resolve(entry), publicDir: path.resolve("public"), onProgress: () => {} });
const browser = await renderer.openBrowser("chrome", { chromiumOptions });
const composition = await renderer.selectComposition({ serveUrl, id, inputProps: props, puppeteerInstance: browser });
const fps = composition.fps;
const last = composition.durationInFrames - 1;

let seconds = [];
for (const s of specs) {
  const m = s.match(/^([\d.]+)-([\d.]+)(?:\/([\d.]+))?$/);
  if (m) {
    const step = Number(m[3] || 1 / fps);
    for (let t = Number(m[1]); t <= Number(m[2]) + 1e-9; t += step) seconds.push(Number(t.toFixed(4)));
  } else seconds.push(Number(s));
}
if (every) for (let t = 0; t <= last / fps + 1e-9; t += Number(every)) seconds.push(Number(t.toFixed(4)));
seconds = [...new Set(seconds)].filter((t) => Number.isFinite(t)).sort((a, b) => a - b);
if (!seconds.length) {
  console.error("no times given");
  process.exit(1);
}

for (const s of seconds) {
  const frame = Math.max(0, Math.min(last, Math.round(s * fps)));
  const name = `t${s.toFixed(2).padStart(7, "0")}.${png ? "png" : "jpg"}`;
  await renderer.renderStill({
    serveUrl,
    composition,
    frame,
    inputProps: props,
    output: path.join(outDir, name),
    imageFormat: png ? "png" : "jpeg",
    ...(png ? {} : { jpegQuality: 88 }),
    scale,
    puppeteerInstance: browser,
    chromiumOptions,
  });
  process.stdout.write(".");
}
await browser.close({ silent: true });
console.log(` ${seconds.length} stills of ${id} (${composition.width}x${composition.height} @ ${fps} fps, scale ${scale}) in ${outDir}`);
