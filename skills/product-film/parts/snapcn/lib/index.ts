// From snapcn (MIT, Copyright (c) 2026 Sri Nath), github.com/shadcn-labs/snapcn.
// Fetched 2026-11-06 (repo commit 9c57e1b) from https://snapcn.dev/r/snap-cn-ui.json; only import paths changed.
// snapcn UI Core · snapcn — https://snapcn.dev/docs/components
export {
  mixOklch,
  oklchToRgb,
  parseColor,
  rgbToOklch,
  toCss,
  withAlpha,
} from "./color";
export { FONT_NAMES, FONTS, resolveFont } from "./fonts";
export type { ItemHost } from "./item";
export { Item, ItemHostProvider } from "./item";
export type { EasingName, SpringName } from "./motion";
export { easings, springs } from "./motion";
export type { SnapCnTheme, SnapCnUIProviderProps } from "./theme";
export {
  defaultDarkTheme,
  defaultLightTheme,
  SnapCnUIProvider,
  useSnapCnTheme,
} from "./theme";
export type { TypewriterOptions, TypewriterState } from "./timeline";
export {
  clamp01,
  framesFor,
  revealCount,
  revealedText,
  useCurrentState,
  useStateTransition,
  useTypewriter,
} from "./timeline";
export type { Step } from "./types";
