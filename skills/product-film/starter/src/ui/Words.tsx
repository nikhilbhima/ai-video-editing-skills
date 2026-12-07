import React from "react";
import { OUT, prog } from "../lib/ease";

// A line whose words rise out of a blur one by one, each at its own time
// (from voice data, so they land as they are said). Words land a hair BEFORE
// the voice says them (lead), which reads faster, not late.
export const Words: React.FC<{
  t: number;
  words: { w: string; at: number }[];
  size: number;
  color: string;
  highlight?: Record<string, string>; // word -> colour, e.g. the brand name in the accent
  lead?: number;
  dur?: number;
}> = ({ t, words, size, color, highlight = {}, lead = 0.06, dur = 0.45 }) => (
  <>
    {words.map((w, i) => {
      const on = prog(t, w.at - lead, dur, OUT);
      const key = w.w.replace(/[^\p{L}\p{N}]/gu, "").toLowerCase();
      return (
        <span
          key={i}
          style={{
            display: "inline-block",
            marginRight: i < words.length - 1 ? size * 0.26 : 0,
            opacity: Math.min(1, on * 1.4),
            transform: `translateY(${(1 - on) * size * 0.32}px)`,
            filter: `blur(${(1 - on) * 14}px)`,
            color: highlight[key] ?? color,
          }}
        >
          {w.w}
        </span>
      );
    })}
  </>
);
