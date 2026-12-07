// A real macOS pointer (Remotion's @remotion/mac-cursors art) that travels on arcs between
// points and dips on each click. Written for this skill; MIT like the rest of it.
// Needs @remotion/mac-cursors at the same exact version as remotion.
import React from "react";
import { Easing, Img, interpolate, useCurrentFrame } from "remotion";
import { resolveCursor } from "@remotion/mac-cursors";

export type Point = { x: number; y: number };

export type PointerMove = {
  /** Frame the move starts, inside the enclosing Sequence. */
  at: number;
  to: Point;
  /** Travel time in frames. Default 18. */
  frames?: number;
  /** Click on arrival. */
  click?: boolean;
  /** A @remotion/mac-cursors name for this leg: "default", "pointer" (the hand), "text". */
  cursor?: string;
};

export interface ArcPointerProps {
  start: Point;
  moves: PointerMove[];
  /** Height of the cursor art in px. The glyph fills about half of it: 72 gives a pointer about 36 px tall. */
  size?: number;
  /** How far the path bows, as a share of the leg's length. 0 is a straight line. */
  bend?: number;
  /** Frames a click takes (press and release). */
  clickFrames?: number;
}

const EASE = Easing.inOut(Easing.cubic);
const DEFAULT_FRAMES = 18;

/** The frames where clicks land, for placing click sounds in the mix. */
export const clickFramesOf = (moves: PointerMove[]): number[] =>
  moves.filter((m) => m.click).map((m) => m.at + (m.frames ?? DEFAULT_FRAMES));

const along = (a: Point, b: Point, bend: number, p: number): Point => {
  // A quadratic curve whose control point sits off the midpoint, at a right angle to the leg.
  const mx = (a.x + b.x) / 2;
  const my = (a.y + b.y) / 2;
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const c = { x: mx - dy * bend, y: my + dx * bend };
  const q = 1 - p;
  return {
    x: q * q * a.x + 2 * q * p * c.x + p * p * b.x,
    y: q * q * a.y + 2 * q * p * c.y + p * p * b.y,
  };
};

export const ArcPointer: React.FC<ArcPointerProps> = ({
  start,
  moves,
  size = 72,
  bend = 0.18,
  clickFrames = 8,
}) => {
  const frame = useCurrentFrame();
  const legs = [...moves].sort((a, b) => a.at - b.at);

  let from = start;
  let pos = start;
  let cursor = "default";
  let press = 0;
  for (const leg of legs) {
    const dur = leg.frames ?? DEFAULT_FRAMES;
    if (frame < leg.at) break;
    const p = interpolate(frame, [leg.at, leg.at + dur], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: EASE,
    });
    pos = along(from, leg.to, bend, p);
    cursor = leg.cursor ?? cursor;
    if (leg.click) {
      const land = leg.at + dur;
      press = interpolate(frame, [land, land + clickFrames / 2, land + clickFrames], [0, 1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
    }
    from = leg.to;
  }

  const art = resolveCursor(cursor) ?? resolveCursor("default");
  if (!art) return null;
  const native = art.height ?? 32;
  const k = size / native;
  const s = k * (1 - 0.12 * press);

  return (
    <Img
      src={art.src}
      style={{
        position: "absolute",
        left: pos.x - art.hotspot.x * s,
        top: pos.y - art.hotspot.y * s,
        width: (art.width ?? 32) * s,
        height: native * s,
        pointerEvents: "none",
        filter: "drop-shadow(0 2px 3px rgba(0,0,0,0.35))",
      }}
    />
  );
};
