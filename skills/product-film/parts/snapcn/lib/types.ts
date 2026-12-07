// From snapcn (MIT, Copyright (c) 2026 Sri Nath), github.com/shadcn-labs/snapcn.
// Fetched 2026-11-06 (repo commit 9c57e1b) from https://snapcn.dev/r/snap-cn-ui.json; only import paths changed.
// snapcn UI Core · snapcn — https://snapcn.dev/docs/components
export interface Step<S extends string = string> {
  at: number;
  state: S;
  duration?: number;
}
