// Ported from HyperFrames (Apache-2.0, HeyGen), github.com/heygen-com/hyperframes, commit de2d21a,
// registry/blocks/macos-notification/macos-notification.html. License: ./LICENSE.
// Changes: the HTML and its GSAP timeline are rewritten as a React component on Remotion's frame
// (GSAP power3 = Easing.poly(4)). Sizes, colors and timing are kept. The app name, icon, title,
// body, time label, timing and scale are props; HyperFrames' own icon became a neutral default.
import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface MacNotificationProps {
  appName?: string;
  title?: string;
  body?: string;
  /** The small grey label on the right of the header. */
  time?: string;
  /** The app's real icon (an <Img> of it). Drawn at 36 x 36 inside a rounded square. */
  icon?: React.ReactNode;
  /** Seconds, from the start of the enclosing Sequence. */
  enterAt?: number;
  /** Seconds; null keeps the banner on screen. */
  exitAt?: number | null;
  /** 1 is the real size at 1080p (380 px wide). Films usually want 2 or more, or a camera push. */
  scale?: number;
  /** Distance from the top-right corner at scale 1, in px. */
  inset?: number;
  fontFamily?: string;
}

const OUT = Easing.out(Easing.poly(4));
const IN = Easing.in(Easing.poly(4));
const ENTER_S = 0.5;
const EXIT_S = 0.3;
const TRAVEL = 420;

const DefaultIcon: React.FC = () => (
  <div style={{ width: 36, height: 36, borderRadius: 8, background: "rgba(255,255,255,0.18)" }} />
);

export const MacNotification: React.FC<MacNotificationProps> = ({
  appName = "App",
  title = "Title",
  body = "Body text, up to two lines.",
  time = "now",
  icon,
  enterAt = 0.2,
  exitAt = 4.2,
  scale = 1,
  inset = 24,
  fontFamily = "Inter, sans-serif",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const enter = interpolate(t, [enterAt, enterAt + ENTER_S], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: OUT,
  });
  const exit =
    exitAt === null
      ? 0
      : interpolate(t, [exitAt, exitAt + EXIT_S], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: IN,
        });
  const x = (1 - enter) * TRAVEL + exit * TRAVEL;
  const opacity = enter * (1 - exit);

  return (
    <div
      style={{
        position: "absolute",
        top: inset * scale,
        right: inset * scale,
        width: 380,
        transform: `scale(${scale}) translateX(${x}px)`,
        transformOrigin: "top right",
        opacity,
        background: "rgba(30, 30, 30, 0.82)",
        backdropFilter: "blur(40px)",
        WebkitBackdropFilter: "blur(40px)",
        borderRadius: 16,
        padding: 16,
        boxShadow: "0 8px 32px rgba(0, 0, 0, 0.4), inset 0 0 0 0.5px rgba(255, 255, 255, 0.1)",
        display: "flex",
        gap: 12,
        alignItems: "flex-start",
        fontFamily,
      }}
    >
      <div style={{ width: 36, height: 36, borderRadius: 8, flexShrink: 0, overflow: "hidden" }}>
        {icon ?? <DefaultIcon />}
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: 2,
          }}
        >
          <span
            style={{
              fontSize: 13,
              fontWeight: 600,
              color: "rgba(255, 255, 255, 0.5)",
              textTransform: "uppercase",
              letterSpacing: "0.02em",
            }}
          >
            {appName}
          </span>
          <span style={{ fontSize: 13, fontWeight: 400, color: "rgba(255, 255, 255, 0.35)" }}>
            {time}
          </span>
        </div>
        <div
          style={{ fontSize: 15, fontWeight: 600, color: "#ffffff", lineHeight: 1.3, marginBottom: 2 }}
        >
          {title}
        </div>
        <div
          style={{
            fontSize: 13,
            fontWeight: 400,
            color: "rgba(255, 255, 255, 0.6)",
            lineHeight: 1.35,
            display: "-webkit-box",
            WebkitLineClamp: 2,
            WebkitBoxOrient: "vertical",
            overflow: "hidden",
          }}
        >
          {body}
        </div>
      </div>
    </div>
  );
};
