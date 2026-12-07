import voice from "../data/voice.json";

// Voice takes as measured by scripts/voicedata.py: length, first sound (onset),
// per-frame envelope and smoothed level, and words with their times (relative
// to the onset). A word is heard at  start + onset + word.a.
export type Word = { w: string; a: number; b: number };
export type Take = { dur: number; onset: number; start: number; end: number; env: number[]; level: number[]; words: Word[] };
export const TAKES = voice as unknown as Record<string, Take>;

// Text lands a little AHEAD of the voice: the eye reads faster than a voice speaks,
// and a word that appears late reads as lag. PACE scales the word times inside a
// line (the first word still lands on the voice's first sound): 0.9 = each later
// word lands 10 % early. 1 = exactly as said; about 0.55 suits a line shown with
// no voice at all.
export const PACE = 0.9;

// Words of a line with the time each one lands in the film. With a measured take
// the words land as they are said (scaled by pace); without one (no voiceover yet,
// or a silent film) they land on an even rhythm, faster than a voice would say them.
export const timedWords = (take: string, text: string, start: number, gap = 0.16, pace = PACE) => {
  const t = TAKES[take];
  if (t && t.words.length) return t.words.map((w) => ({ w: w.w, at: start + t.onset + w.a * pace }));
  return text.split(/\s+/).map((w, i) => ({ w, at: start + i * gap }));
};

// how loud a take is at film time t if it starts at `start` (0..1)
export const levelOf = (take: string, start: number, t: number, fps: number) => {
  const tk = TAKES[take];
  if (!tk) return 0;
  const i = Math.floor((t - start) * fps);
  return i >= 0 && i < tk.level.length ? tk.level[i] : 0;
};
