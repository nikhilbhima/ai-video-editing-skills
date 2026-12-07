import React from "react";
import { AbsoluteFill } from "remotion";
import { BRAND, FONT } from "../brand";
import { IN_OUT, OUT, mix, prog } from "../lib/ease";

// The end card: the mark slides in, the name lands, the URL follows, and one small
// playful beat at the end (here the mark's dot pops). Replace the placeholder mark
// with the product's real logo as an SVG or a PNG in public/.
export const Lockup: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.1) return null;
  const mark = prog(t, at, 0.6, OUT);
  const name = prog(t, at + 0.18, 0.6, OUT);
  const url = prog(t, at + 0.55, 0.5, OUT);
  // the dot overshoots to 1.25 and settles back to 1 (no snap)
  const popUp = prog(t, at + 1.2, 0.22, OUT);
  const popBack = prog(t, at + 1.42, 0.3, IN_OUT);
  const dot = mix(mix(0, 1.25, popUp), 1, popBack);
  const c = BRAND.colors;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", fontFamily: FONT }}>
      <div style={{ display: "flex", alignItems: "center", gap: 36 }}>
        <div
          style={{
            width: 120,
            height: 120,
            borderRadius: 32,
            background: c.accent,
            opacity: mark,
            transform: `translateX(${mix(-60, 0, mark)}px) scale(${mix(0.8, 1, mark)})`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            position: "relative",
          }}
        >
          <span style={{ color: c.ground, fontSize: 72, fontWeight: 700, lineHeight: 1 }}>{BRAND.name[0].toUpperCase()}</span>
          <div
            style={{
              position: "absolute",
              right: -10,
              top: -10,
              width: 28,
              height: 28,
              borderRadius: 14,
              background: c.ink,
              transform: `scale(${dot})`,
            }}
          />
        </div>
        <div style={{ color: c.ink, fontSize: 132, letterSpacing: "-0.045em", opacity: name, transform: `translateY(${mix(30, 0, name)}px)` }}>
          {BRAND.name}
        </div>
      </div>
      <div style={{ position: "absolute", top: 700, color: c.dim, fontSize: 46, letterSpacing: "-0.01em", opacity: url, transform: `translateY(${mix(16, 0, url)}px)` }}>
        {BRAND.url}
      </div>
    </AbsoluteFill>
  );
};
