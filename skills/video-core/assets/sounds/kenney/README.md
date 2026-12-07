# Recorded sounds to layer over the synthesized kit

25 files picked from three of Kenney's sound packs (kenney.nl): Interface Sounds, Impact Sounds and
UI Audio. All CC0: free for commercial films, no credit needed, fine to keep in a repo. The packs'
license files are in this folder. Files are Vorbis OGG at 44.1 kHz; `mix.py` reads them as they are.

Why they are here: the free synthesized kit's knocks and hits are mostly bass, and a phone speaker
plays almost nothing under 300 Hz. One of these on the same moment gives the effect a top a phone
can play (`layers` in `scripts/mix.py`; video-core's `references/sound.md`, Effects that read over the music).

Nobody on the making side has heard them: they were picked by name and by measurement (length,
attack, where the energy sits). Let the user's ears confirm the choice.

| File | Length | Where its energy is | Use it for |
|---|---|---|---|
| `impactGeneric_light_001`, `_003`, `_004` | 115 to 137 ms | two thirds under 300 Hz, a quarter at 800 to 4500 Hz | a landing, a soft knock |
| `impactWood_light_000`, `_002`, `_004` | 263 ms | half or more at 300 to 800 Hz | a block settling, a wooden tap; a run of them |
| `impactMetal_medium_000`, `_001`, `_002` | 116 to 269 ms | two thirds or more at 800 to 4500 Hz | a hit on metal (a car roof, a lamp post) |
| `impactPlate_medium_000`, `_001` | about 610 ms | over half under 300 Hz, the rest spread up to 4500 Hz | a bigger, messier hit |
| `click_001` | 97 ms | spread from lows to 4500 Hz | a full click |
| `click_002`, `click_003` | 12 and 7 ms | nine tenths at 800 to 4500 Hz | a key, over a synthesized key |
| `click4`, `click5` | about 36 ms | 800 Hz and up | a lighter key |
| `tick_001`, `tick_002` | 45 and 20 ms | mostly above 4500 Hz | a tick, a counter |
| `select_001` | 40 ms | mostly 800 to 4500 Hz | a small confirm |
| `drop_001` | 132 ms | nine tenths at 800 to 4500 Hz | something set down |
| `switch_002` | about 600 ms file, a 21 ms click | mostly 800 to 4500 Hz | a latch, a lock |
| `pluck_001` | 100 ms | 800 Hz and up | a small bright accent |
| `mouseclick1`, `mouserelease1` | about 60 ms | almost all above 4500 Hz | a pointer click and release |
| `rollover2` | 54 ms | mostly 800 to 4500 Hz | a hover |

Levels that worked in practice (a layer's gain is added to the event's): a knock 3 dB under
the synthesized landing, a block 3 dB over it in a quiet run, a click 10 dB under the key. Cut each
layer's lows with `"hp": 250`. Rotate files and vary `rate` so no two repeats are the same.

More of the same, all CC0: the full packs at kenney.nl/assets (ten sound packs, about 15 MB).
