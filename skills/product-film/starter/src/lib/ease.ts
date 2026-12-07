import { Easing, interpolate } from "remotion";

// One easing for almost everything: a fast, confident start that settles long
// ("expo out"), the way most launch films move.
export const OUT = Easing.bezier(0.16, 1, 0.3, 1);
export const IN_OUT = Easing.bezier(0.65, 0, 0.35, 1);
export const IN = Easing.bezier(0.7, 0, 0.84, 0);

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

// progress of t (seconds) through [a, a + d], eased, clamped to 0..1
export const prog = (t: number, a: number, d: number, ease = OUT) =>
  interpolate(t, [a, a + d], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

export const mix = (a: number, b: number, p: number) => a + (b - a) * p;
