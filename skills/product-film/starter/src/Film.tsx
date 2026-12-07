import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { CameraMotionBlur } from "@remotion/motion-blur";
import { BRAND, FONT } from "./brand";
import { FPS, MIX_FILE, T } from "./lib/time";
import { IN, OUT, mix, prog } from "./lib/ease";
import { flash, shake } from "./lib/fx";
import { timedWords } from "./lib/voice";
import { Grain } from "./ui/Grain";
import { Words } from "./ui/Words";
import { Lockup } from "./ui/Lockup";

// A 13 second sample that shows the shape of every product film here:
// a fast hook, an early drop (aim for 10-14 s in a real film), one idea per
// beat, every line holding at least 1.5 s after its last word lands, no empty
// frame between beats, and an end card. Replace the beats; keep the habits.
// With a voiceover, set each next beat in timeline.json at least 1.5 s after the
// previous line's last word (voice.json gives the word times).

const C = BRAND.colors;

// the hits the camera feels: (seconds, how hard, how fast it settles)
const HITS = [
  { at: T.hook, amp: 3, decay: 0.25 },
  { at: T.drop, amp: 30, decay: 0.4 },
  { at: T.claim, amp: 6, decay: 0.2 },
  { at: T.lockup, amp: 4, decay: 0.35 },
];

const line = (size: number): React.CSSProperties => ({
  position: "absolute",
  left: 0,
  right: 0,
  textAlign: "center",
  fontFamily: FONT,
  fontWeight: 500,
  fontSize: size,
  lineHeight: 1.1,
  letterSpacing: "-0.04em",
  whiteSpace: "nowrap",
});

// the name slams in from huge on the drop: a fast move, so it gets true motion blur.
// It reads the frame ITSELF: CameraMotionBlur renders its children at several
// sub-frame times, and a `t` passed down from the parent would freeze every sample
// on the same frame (no blur at all).
const Slam: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const p = prog(t, T.drop, 0.32, OUT);
  const out = prog(t, T.claim - 0.25, 0.3, IN);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: 1 - out }}>
      <div style={{ ...line(260), position: "relative", color: C.ink, transform: `scale(${mix(3.2, 1, p) * mix(1, 1.06, prog(t, T.drop, 2))})` }}>
        {BRAND.name}
        <span style={{ color: C.accent }}>.</span>
      </div>
    </AbsoluteFill>
  );
};

export const Film: React.FC<{ mix: boolean }> = ({ mix: withMix }) => {
  const t = useCurrentFrame() / FPS;
  const s = shake(t, HITS);
  const hit = Math.max(flash(t, T.drop, 0.22) * 0.7, flash(t, T.claim, 0.12) * 0.15);

  // act 1: the hook, then a second line; each leaves as the next arrives (no gap)
  const hook = timedWords("hook", BRAND.hook, T.hook);
  const two = timedWords("line2", BRAND.line2, T.line2);
  const hookOut = prog(t, T.line2 - 0.36, 0.3, IN); // gone before the next line lands: never two lines in one place
  const twoOut = prog(t, T.drop - 0.12, 0.12, IN);
  const lead = 1 + 0.06 * prog(t, 0, T.drop, (x) => x); // the camera leans in until the drop

  const fast = t >= T.drop && t < T.drop + 0.3; // only blur while the move is fast
  const slam = <Slam />;

  return (
    <AbsoluteFill style={{ background: C.ground, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${s.x}px, ${s.y}px) rotate(${s.r}deg) scale(${1 + Math.min(0.04, s.a * 0.0012)})` }}>
        {t < T.drop ? (
          <AbsoluteFill style={{ transform: `scale(${lead})` }}>
            {/* a point of light that opens on the first hit: never an empty black frame,
                not even frame 0 (X shows it as the cover before the video plays) */}
            <AbsoluteFill
              style={{
                opacity: mix(0.4, 1, prog(t, 0, 0.4)) * (1 - twoOut),
                background: `radial-gradient(ellipse ${mix(2, 40, prog(t, 0, 1.2))}% ${mix(2, 22, prog(t, 0, 1.2))}% at 50% 52%, ${C.accent}33, transparent 70%)`,
              }}
            />
            <div style={{ ...line(110), top: 470, color: C.ink, opacity: 1 - hookOut, transform: `translateY(${-hookOut * 60}px)`, filter: `blur(${hookOut * 10}px)` }}>
              <Words t={t} words={hook} size={110} color={C.ink} />
            </div>
            <div style={{ ...line(110), top: 470, color: C.ink, opacity: 1 - twoOut }}>
              <Words t={t} words={two} size={110} color={C.ink} />
            </div>
          </AbsoluteFill>
        ) : null}

        {t >= T.drop && t < T.claim + 0.1 ? (fast ? <CameraMotionBlur shutterAngle={240} samples={7}>{slam}</CameraMotionBlur> : slam) : null}

        {t >= T.claim - 0.1 && t < T.lockup ? (
          <div style={{ ...line(120), top: 470, opacity: 1 - prog(t, T.lockup - 0.25, 0.25, IN) }}>
            <Words t={t} words={timedWords("claim", BRAND.claim, T.claim, 0.12)} size={120} color={C.ink} />
          </div>
        ) : null}

        <Lockup t={t} at={T.lockup} />
      </AbsoluteFill>

      {/* the light of the hits */}
      {hit > 0.002 ? (
        <AbsoluteFill
          style={{
            mixBlendMode: "screen",
            opacity: hit,
            background: `radial-gradient(ellipse 70% 65% at 50% 50%, rgba(255, 220, 190, 1), ${C.accent}88 45%, transparent 80%)`,
          }}
        />
      ) : null}
      <Grain />
      {withMix && MIX_FILE ? <Audio src={staticFile(MIX_FILE)} /> : null}
    </AbsoluteFill>
  );
};
