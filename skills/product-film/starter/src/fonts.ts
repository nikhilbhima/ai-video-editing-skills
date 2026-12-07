import { loadFont } from "@remotion/fonts";
import { continueRender, delayRender, staticFile } from "remotion";
import { BRAND } from "./brand";

// Hold every frame until the brand font files have loaded, or the first frames
// render in the fallback face. Put the woff2 files in public/fonts and list them in
// BRAND.fonts. A variable font needs its weight RANGE ("100 900"), or the browser
// treats it as one fixed weight and every fontWeight looks the same.
if (BRAND.fonts.length) {
  const handle = delayRender("brand fonts");
  Promise.all(
    BRAND.fonts.map((f) => loadFont({ family: BRAND.fontFamily, url: staticFile(f.file), weight: f.weight, style: f.style ?? "normal" })),
  )
    .then(() => continueRender(handle))
    .catch((err) => {
      console.error("a brand font failed to load", err);
      continueRender(handle);
    });
}
