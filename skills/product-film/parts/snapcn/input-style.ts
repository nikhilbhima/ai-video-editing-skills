// From snapcn (MIT, Copyright (c) 2026 Sri Nath), github.com/shadcn-labs/snapcn.
// Fetched 2026-11-06 (repo commit 9c57e1b) from https://snapcn.dev/r/input.json; only import paths changed.
// Trimmed to the one helper the scenes use (inputStyleContext); the Tailwind Input itself is left out.
import { mixOklch, type SnapCnTheme } from "./lib";

export interface InputStyleContext {
  idleBorder: string;
  hoverBorder: string;
  activeBorder: string;
  invalidBorder: string;
  ring: string;
  invalidRing: string;
  background: string;
  hoverBackground: string;
  foreground: string;
  mutedForeground: string;
}

export function inputStyleContext(theme: SnapCnTheme): InputStyleContext {
  return {
    idleBorder: theme.input,
    hoverBorder: mixOklch(theme.input, theme.foreground, 0.18),
    activeBorder: theme.ring,
    invalidBorder: theme.destructive,
    ring: mixOklch(theme.background, theme.ring, 0.5),
    invalidRing: mixOklch(theme.background, theme.destructive, 0.4),
    background: theme.background,
    hoverBackground: mixOklch(theme.background, theme.muted, 0.4),
    foreground: theme.foreground,
    mutedForeground: theme.mutedForeground,
  };
}
