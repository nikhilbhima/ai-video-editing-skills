# Changelog

All notable changes are listed here. Versions follow [Semantic Versioning](https://semver.org).

## Unreleased

- `tts.py breeze`: Breeze TTS 2, the best free voice, on Apple silicon Macs. The voice column
  describes the voice in words; one model load serves every take in a run. Kokoro stays the free
  voice on other machines. The doctor reports both.
- First public version: `video-core`, `video-references` and six styles (`talk-clips`,
  `paper-collage`, `product-film`, `match-cut`, `screen-demo`, `event-recap`).
- Example films for `product-film`, `match-cut`, `screen-demo` and a one-take 3D world, with the numbers behind each.
- `product-film` gains an eighth look, UI story (a new look told in the app's own UI, about 20 s),
  with its example film.
- `product-film` gains a ninth look, one day (one screen from morning to night, the product in every
  app, cut to a real song), with its example film.
- `scripts/add_example.py`: add a finished film to `examples/` in one command; `check.py` fails
  while an entry is unfinished.
- `video-core` gains `references/hooks.md` (hooks and retention for short videos, with credits) and
  a "What is working in a niche" step in `research.md` using Monid's free Reddit, TikTok and YouTube
  tools.
- `video-core` moves gain the layer split (one photo split into its objects with an image model,
  spread apart in depth and rebuilt piece by piece), with its example film; `research.md` adds
  Monid's free X search.
- `product-film` gains a tenth look, year wrapped (a brand's year as a deck of vertical cards cut to
  one track, each card also a slide of a swipe post); `video-core` gains the card pack swipe move, a
  matched set of generated card art, two mixing gotchas (a doubled hit, a run of effects under the
  limiter) and single clips for a swipe post.
- From a study of saved reels and repos: `video-core` moves gain the calendar hub, design-studio type
  and image, a number ladder, stacked eye strips, one person in colour, grid lines over footage, a
  breakdown reel and a list of effect names mapped to HyperFrames blocks; `sound.md` gains two real
  sound-effect maps; `hooks.md` gains story-reel hooks; `directing.md` and `finish.md` gain what the
  agent sees shows up in the film, where films break and a cue sheet for sound; `tools.md` gains
  Supercut, Subtle, OpenScreen, sculta, Seedance 2.5 edits and free footage helpers. `match-cut`
  points to Supercut for faces, words and motion; `talk-clips` gains phone footage in HDR (tested
  with Apple's `avconvert`), a grid-paper cutaway and captions beside the head; `screen-demo` gains
  OpenScreen.
