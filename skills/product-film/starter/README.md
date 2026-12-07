# Starter film

A 13 second Remotion film that already does what every product film in this skill does:
one clock file, words that land as they are said, a drop with a flash, a shake
and true motion blur, a line per beat that holds long enough to read, and an end
card. It renders as is. Copy it, then replace the beats.

Below, `PF` is the path to the `product-film` skill folder and `VC` the path to
the `video-core` skill folder next to it.

    cp -R "$PF/starter" my-film && cd my-film
    npm install                 # about 450 MB of node_modules; ask the user first
    npm run studio              # live preview in the browser
    npx remotion render src/index.ts Film out/film.mp4 --muted --crf=14   # first render downloads headless Chrome, about 190 MB

Where things live:

- `src/brand.ts`: name, URL, lines, colours, font. Start here.
- `src/data/timeline.json`: every time in seconds (`T`), the music bed and the
  sound events. `src/lib/time.ts` reads it for the picture and
  `$VC/scripts/mix.py` reads it for the sound, so they never drift.
- `src/data/voice.json`: written by `$VC/scripts/voicedata.py`. When a take named
  `hook` exists there, the hook's words land as the voice says them.
- `src/Film.tsx`: the beats. `src/ui/`: `Words` (word by word), `Lockup`
  (end card), `Grain`. `src/lib/`: easing, shake and flash, voice data.

The sound: generate and measure music and voices, list them in
`timeline.json` (`music`, `events`), then:

    python3 "$VC/scripts/mix.py" src/data/timeline.json public/audio/mix.wav
    npx remotion render src/index.ts Film out/film.mp4 --muted --crf=14
    python3 "$VC/scripts/master.py" out/film.mp4 out/film-master.mp4 --audio public/audio/mix.wav
    python3 "$VC/scripts/deliver.py" out/film-master.mp4 out/deliver

The mix goes onto the picture in `master.py`, not inside the render: a mix
rendered by Remotion and re-encoded lands about 43 ms late. Set
`"mixFile": "audio/mix.wav"` only to hear the sound in the Studio preview.

Stills at chosen seconds, from one bundle and one browser:

    node "$PF/scripts/stills.mjs" Film out/stills 0.5 3 6.2 9

Fonts: put a free font (Inter, Geist, Host Grotesk, any OFL Google Font) in
`public/fonts` and list it in `BRAND.fonts`. Never ship the Mac's San Francisco
(SF Pro) in a film.

Every line must hold at least 1.5 s after its last word is fully in;
`timeline.json` (`_holds`) shows the arithmetic for the sample.

Keep every `remotion` and `@remotion/*` package on the same exact version.

Remotion is free for individuals and companies of up to 3 people; a bigger
company needs a Remotion company licence (remotion.dev/license).
