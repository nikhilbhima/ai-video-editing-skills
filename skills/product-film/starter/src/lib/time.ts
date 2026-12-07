// The film's ONE clock. Every time is in seconds and lives in data/timeline.json,
// which scripts/mix.py reads too, so picture and sound never drift. Re-timing the
// film is editing numbers in that one file. Measure the music (beatgrid.py,
// onsets.py) and write what you measured, never a guess.
import timeline from "../data/timeline.json";

export const FPS = timeline.fps;
export const fr = (sec: number) => Math.round(sec * FPS);
export const BEAT = 60 / timeline.bpm;
export const BAR = BEAT * 4;
// the start of bar n, counted from the first measured beat
export const bar = (n: number) => timeline.firstBeat + n * BAR;
export const T = timeline.T;
export const FILM_SECONDS = timeline.duration;
export const MIX_FILE = timeline.mixFile as string | null;
