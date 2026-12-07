// A whip pan between two scenes, built by hand: both translate together and a blur runs
// along the move, strongest mid-whip. Written for this skill; MIT like the rest of it.
// Use it instead of @remotion/transitions' blurSlide, which redraws the scene through
// Chrome's HTML-in-canvas and dropped parts of a busy scene (references/parts.md).
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

const EASE = Easing.bezier(0.65, 0, 0.35, 1);

export interface WhipProps {
  /** Frame the whip starts. */
  at: number;
  /** Length in frames; 12 to 18 reads as a whip. */
  frames?: number;
  /** Peak blur in px along the move. */
  blur?: number;
  /** "left" moves both scenes left (the next one comes in from the right). */
  direction?: "left" | "right" | "up" | "down";
  /** The scene before the whip and the one after. Both read the same frame as the parent. */
  from: React.ReactNode;
  to: React.ReactNode;
}

export const Whip: React.FC<WhipProps> = ({ at, frames = 16, blur = 80, direction = "left", from, to }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const p = interpolate(frame, [at, at + frames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: EASE,
  });
  const b = Math.sin(Math.PI * p) * blur;
  const horizontal = direction === "left" || direction === "right";
  const sign = direction === "left" || direction === "up" ? -1 : 1;
  const span = horizontal ? width : height;
  const move = (d: number) => (horizontal ? `translateX(${d}px)` : `translateY(${d}px)`);
  const id = `whip-${at}`;
  const filter = b > 0.5 ? `url(#${id})` : undefined;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id={id} x={horizontal ? "-10%" : "0%"} y={horizontal ? "0%" : "-10%"} width={horizontal ? "120%" : "100%"} height={horizontal ? "100%" : "120%"}>
          <feGaussianBlur stdDeviation={horizontal ? `${b.toFixed(2)} 0` : `0 ${b.toFixed(2)}`} />
        </filter>
      </svg>
      {frame < at + frames ? (
        <AbsoluteFill style={{ transform: move(sign * p * span), filter }}>{from}</AbsoluteFill>
      ) : null}
      {frame >= at ? (
        <AbsoluteFill style={{ transform: move(-sign * (1 - p) * span), filter }}>{to}</AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
