import { noise2D } from "@remotion/noise";

// Hits the camera feels: each one shakes the frame, then the shake dies away.
// Deterministic: the same frame always shakes the same way (renders are frame by frame).
export type Hit = { at: number; amp: number; decay: number };

export const shake = (t: number, hits: Hit[]) => {
  let a = 0;
  for (const h of hits) if (t >= h.at) a += h.amp * Math.exp(-(t - h.at) / h.decay);
  return {
    x: noise2D("sx", t * 22, 0) * a,
    y: noise2D("sy", 0, t * 22) * a,
    r: noise2D("sr", t * 9, 3) * a * 0.012,
    a,
  };
};

// A light that flashes on a hit and falls away fast.
export const flash = (t: number, at: number, decay = 0.14) => (t < at ? 0 : Math.exp(-(t - at) / decay));
