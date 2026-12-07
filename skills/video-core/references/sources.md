# Sources: footage, pictures, music, sounds and fonts you may publish

Where to find material the user may put in a published film, paid work included, and how to search
it by words. Every licence below was read on the source's own pages in December 2026 (a recent
archived copy where a site blocks scripts). Terms change: open the file's own page before you use
it, and record what it said. Not legal advice; when money or
a big brand is involved, the user should read the terms themselves. The rules for each kind of
material (engines, code, AI music, voices) are in `licenses.md`.

## Rights in plain words

- **Public domain (PD)**: no copyright left (it expired, or it is a US federal government work).
  Use it for anything, no credit needed. In the US, works published in 1930 or earlier are PD in
  2026; sound recordings only up to 1925. Terms differ by country. A PD film can still carry
  copyrighted music, clips or artwork inside it.
- **Public Domain Mark (PDM)**: a label meaning "someone believes this is PD". It is not a licence;
  trust it as far as you trust whoever applied it.
- **CC0**: the owner gave up every right they could. Treat it like PD.
- **CC BY**: free for any use, paid work included, if you credit the author, name the licence with a
  link, and say if you changed it. Put the credit where the film is posted (description or end card).
- **CC BY-SA**: as CC BY, and anything adapted from it must carry the same licence. Under CC 4.0, music
  synced to moving pictures always counts as an adaptation, so a BY-SA track makes the film BY-SA.
  Keep BY-SA out of client and paid films.
- **ND** (no derivatives): no cuts, crops or edits. Useless in an edit.
- **NC** (non-commercial): "not primarily intended for commercial advantage". A launch film, an ad,
  a brand post or a monetised channel is commercial. Never use NC in those.
- **Royalty-free stock licences** (Pexels, Pixabay, Unsplash, Mixkit): the site's own licence, not
  Creative Commons. Free for commercial use, no credit required, with a list of bans (reselling the
  file as is, using it as a logo, implying a person in it endorses something, packing files into a
  tool or template).
- **People and logos still need care**, even in a CC0 file. A free file clears the copyright of the
  picture only. A recognisable person in an ad or brand film needs their consent (a model release);
  stock sites rarely promise one. Logos, products and insignia in frame are trademarks: never imply
  their owner endorses the film. Free sites can also hold files their uploader had no right to give.
- **No-AI-training clauses** (most stock sites, Sonniss, ZapSplat, NoCopyrightSounds) bar feeding
  the files to a model, not putting them in a film. Never train or fine-tune on them; before using
  one as the input to an AI generator, ask the user.
- **Keep a SOURCES.md in every film folder** (`public/SOURCES.md` in the engines' layout), one line
  per file:

  ```
  | file | source page | author | licence (+ link) | downloaded | credit line / notes |
  | shots/loco.mp4 | https://archive.org/details/Mainline1957 | Prelinger Archives | CC PD dedication | 2026-12-07 | cut 00:41-00:47, regraded |
  ```

  Write it when you download, not at the end. The credits and the post text come from it.

## Search archives by words

```bash
python3 $CORE/scripts/archive.py search "steam locomotive" --type video --collection prelinger
python3 $CORE/scripts/archive.py search "typewriter" --source openverse --type image --license cc0
python3 $CORE/scripts/archive.py search "crowd cheering" --type audio --license by --json found.json
```

It asks the Internet Archive and Openverse (both free, no key) and keeps only files that carry an open
licence: `--license pd` (default: CC0, Public Domain Mark, the old CC public domain dedication),
`cc0`, or `by` (adds CC BY, which needs a credit). SA, ND and NC never come back. Each result
prints its year, licence, title, collection and page; `--json` also saves the file URL and a credit
line. Internet Archive rows outside the Prelinger collection are marked CHECK, because there the
licence is whatever the uploader picked: a live test turned up a 1970s TV series and a 1991 VHS tape
both marked CC0. Open every pick's page, look at what is actually in it, then list it in SOURCES.md.
For museum pictures use `scripts/museum.py` (`research.md`, Found pictures).

How to turn a script into searches: pull the concrete nouns and actions from each line ("a
typesetter at work", "a crowd at a finish line"), search two or three plain phrasings each, and
search by era or place words ("1950s kitchen", "harbour crane"). Old films are catalogued by their
titles and summaries, not by every shot inside, so search for the kind of film that would contain
the shot (an industrial film about printing, a city travelogue), then scrub it.

## Archive film and public-domain footage

- **Internet Archive** (archive.org): about 18 million video items (films, newsreels, home movies,
  ads). A host, not a licensor: it makes no promise about rights, and each item carries its own
  licence or none. Free advanced search API, no key (`https://archive.org/advancedsearch.php?q=...&output=json`;
  filter `licenseurl:*publicdomain*`); send a User-Agent naming your tool and back off on HTTP 429.
  Download from `https://archive.org/download/<id>`.
- **Prelinger Archives** (archive.org/details/prelinger): about 10,500 advertising, educational,
  industrial and amateur films. Not all public domain: the archive says "DO NOT ASSUME" they are.
  Use only items marked with the Creative Commons public domain dedication (about 1,900); for the
  rest the archive asks you to contact it (written agreements are paid; Getty Images sells licensed
  clips). Even a marked film can hold copyrighted music, clips or artwork: cut around them or mute.
  Search: `archive.py search "<words>" --collection prelinger`.
- **US government film** (NARA, catalog.archives.gov): federal works are generally public domain,
  but NARA "does not confirm copyright status" and licenses nothing; donated films can be restricted.
  Universal Newsreels were deeded to the US government without copyright, though a reel can hold
  third-party material. Catalog API needs a free key (10,000 queries a month).
- **Destockd** (destockd.com): 41,000+ shots cut from the FedFlix government films on the Internet
  Archive, searchable by what is on screen ("crowd running"). Free, no account, no credit; it
  believes the footage is public domain but has not cleared it and gives no releases. No documented
  API: search on the site, then check the linked NARA or Internet Archive record before paid use.
- **NASA Image and Video Library** (images.nasa.gov): launches, Earth from orbit, missions. Generally
  not copyrighted in the US; credit "NASA". Never imply NASA endorses anything, never use its
  insignia or logos (they are not public domain, and never with AI imagery), never put current
  astronauts or staff in an ad, and skip items marked as third-party copyright. Free API, no key:
  `GET https://images-api.nasa.gov/search?q=...&media_type=video` (image, video, audio).
- **Library of Congress** (loc.gov/free-to-use): over 100 rights-free sets of photos, posters, maps
  and films; elsewhere rights are per item (read `rights_advisory`). JSON API, no key, 20 requests a
  minute (an hour's block if you go over): `https://www.loc.gov/film-and-videos/?q=...&fo=json`.
- **Europeana** (europeana.eu): film, photos and sound from European archives, rights per item. Search
  with `reusability=open` (PDM, CC0, CC BY, CC BY-SA) and still read each record's `edm:rights`.
  API needs a free personal key: `https://api.europeana.eu/record/v2/search.json?query=...&qf=TYPE:VIDEO&reusability=open`.

## Photos and art (museums and open collections)

`scripts/museum.py` already searches the Cleveland Museum of Art, the Met, NASA and Wikimedia Commons
and keeps only free objects (`research.md`, Found pictures). The rest are for when those run dry.

- **The Met** (metmuseum.github.io): public-domain images under Open Access (objects flagged
  `isPublicDomain`, data CC0). Free API, no key, keep under 80 requests a second:
  `GET https://collectionapi.metmuseum.org/public/collection/v1.1/search?q=...&isPublicDomain=true&hasImages=true`
  (the old v1 search is retired), then `/v1/objects/<id>` for the image.
- **Cleveland Museum of Art** (openaccess-api.clevelandart.org): CC0 images and data for objects
  whose `share_license_status` is CC0. Free API, no key:
  `GET https://openaccess-api.clevelandart.org/api/artworks/?q=...&cc0&has_image=1`. The best source
  for single objects on plain backgrounds, with print-size files.
- **Rijksmuseum** (data.rijksmuseum.nl/policy): Dutch art and objects. Public-domain works carry
  the Public Domain Mark, the data CC0; free for commercial use, credit asked for, never implying
  the museum's endorsement. Free API, no key: `GET https://data.rijksmuseum.nl/search/collection?title=...&imageAvailable=true`
  returns ids; resolve each at `https://id.rijksmuseum.nl/<id>` (`Accept: application/ld+json`) for
  the image and its rights mark. The old `rijksmuseum.nl/api` is gone.
- **National Gallery of Art, Washington** (nga.gov, Open Access): 60,000+ CC0 images of works it
  believes are public domain, commercial use allowed, credit encouraged. No search API: the open
  data is at github.com/NationalGalleryOfArt/opendata (filter `openaccess=1`), images by IIIF.
- **New York Public Library** (digitalcollections.nypl.org): items marked public domain have "no
  known restrictions", credit optional. API needs a free token; always set `publicDomainOnly=true`.
- **Smithsonian Open Access** (si.edu/openaccess): CC0 images across its museums, usable commercially
  with no credit (copyright only); anything not marked CC0 needs written permission. API needs a free
  api.data.gov key.
- **Wikimedia Commons** (commons.wikimedia.org): photos, scans and some video, licence per file
  (PD, CC0, CC BY, CC BY-SA, GFDL). The Foundation gives no warranty on any file's status, and a
  recognisable person in commercial use may need their consent. Free API, no key (send a
  descriptive User-Agent). Keep to PD and CC0, or CC BY with a credit; avoid BY-SA in paid work.
- **Openverse** (openverse.org): one search over openly licensed images and sounds from Commons,
  Flickr, Freesound, museums and more. A search engine, not a licensor: it does not verify
  licences, so open each landing page. Free API, no key for light use (20 results a page,
  100 requests a minute, 1,000 a day): `GET https://api.openverse.org/v1/images/?q=...&license=cc0,pdm`
  or `/v1/audio/`. `archive.py --source openverse` uses it.

## Stock video and photos

Free for commercial use with no credit required, under each site's own licence (check Mixkit's
label per clip). Shared bans: selling or re-uploading the file as is, putting it on another stock
site, using it in a logo or trademark, implying that a person or brand shown endorses the film,
showing an identifiable person in a bad light, and building a competing library. Pexels and Pixabay
also ban health ("suffering from, or medicating for" an ailment) and political uses. Only Coverr
says it holds model releases, and it does not share them; none clears brands or buildings. All five
ban using their files to train AI models or scraping them for that.

- **Pexels** (pexels.com/license): photos and video. API with a free key
  (`Authorization: <key>`; 200 requests an hour). Video: `GET https://api.pexels.com/v1/videos/search?query=...&orientation=portrait&size=large`;
  photos: `/v1/search`. API users must show a link to Pexels. Search concrete subject plus action
  ("barista pouring milk"), then pick the `video_files` entry that matches the film's size.
- **Pixabay** (pixabay.com/service/license-summary): photos, video, music and sound effects under
  one Content License (items published before 9 January 2019 are CC0). API with a free key in the
  `key` parameter, 100 requests a minute, results cached 24 h, no mass downloads:
  `GET https://pixabay.com/api/videos/?key=...&q=...&video_type=film&safesearch=true`. Music and
  sound effects are on the website only.
- **Unsplash** (unsplash.com/license): photos only. The licence does not cover trademarks, logos,
  recognisable people or works of art in a photo. Skip Unsplash+ results (a separate paid licence).
  API needs a registered key (50 requests an hour in demo) and asks for a credit and a download
  ping per photo used: for a film, downloading from the website by hand is simpler.
- **Mixkit** (mixkit.co/license): video, music and sound effects. Each clip page names its licence:
  "Free License" clips are fine for commercial work; "Restricted License" clips are personal use
  only (no ads, no brand posts, no monetised YouTube), and many top results are Restricted. No API,
  and the terms ban bots for mass download: the user downloads by hand.
- **Coverr** (coverr.co/license): free video; it holds model releases for people in its clips (it
  does not hand them out) but none for brands, landmarks or private property. Never register its
  clips with Content ID. Library clips
  marked `is_ai_generated` are AI made: label them if the platform asks. Skip "Premium" and the
  "Sponsored" results from other stock sites. API with a free key (50 requests an hour):
  `GET https://api.coverr.co/videos?query=...&urls=true&filter=-is_ai_generated:true,is_premium:false`.

## Music

Music is where free goes wrong: most "free" tracks are non-commercial, many are registered with
YouTube Content ID, and an ND or SA track cannot be synced to a paid film. For a brand or client
film, prefer a track the user owns or licensed, or AI music on a paid plan (`licenses.md`).

- **Pixabay Music** (pixabay.com/service/license-summary): Content License, commercial use including
  ads when the track is part of a larger work, no credit. Skip tracks with the shield icon: they are
  registered with Content ID (their licence certificate is needed to clear a claim, up to 30 days).
  Website only, no music API.
- **Incompetech** (incompetech.com/music/royalty-free/licenses): Kevin MacLeod's library, CC BY 4.0.
  Paste the credit as text where the film is posted: `"<Title>" Kevin MacLeod (incompetech.com)`,
  then `Licensed under Creative Commons: By Attribution 4.0` and the licence link. Tracks are
  pre-registered with Content ID; a text credit in the description clears a claim. Where a credit
  can't go (an ad), the paid Standard License ($30 a track) needs none. No API: browse the site.
- **Free Music Archive** (freemusicarchive.org/License_Guide): licence per track, about 72% NC. Its
  "Commercial Use" filter also lets in CC BY-ND, which FMA itself says cannot be synced to video:
  use only CC BY and public-domain tracks (about 18%), credit title, artist, source and licence. Some
  artists register their tracks with Content ID. No API, and its terms forbid scripted mining.
- **YouTube Audio Library** (YouTube Studio, sign-in only): free tracks for YouTube videos. Its
  standard licence text shows only inside Studio, so treat those tracks as YouTube only. The
  "Attribution required" tracks are Creative Commons: fine elsewhere with the credit Studio gives.
- **Mixkit music** (mixkit.co/license): "Free License" tracks are fine on the web, social and ads,
  not on broadcast TV, radio or in games; no Content ID registration, no music-only releases.
- **Musopen** (musopen.org): classical recordings, each marked public domain or CC BY. Use the
  public-domain ones; the site says it cannot guarantee user uploads. No documented API.
- **The Open Goldberg Variations** (opengoldbergvariations.org): Bach played by Kimiko Ishizaka,
  released free of copyright, all uses allowed. A real piano under a voice; download from its
  Bandcamp page.
- **ccMixter** (ccmixter.org): licence per upload, about 69% NC. CC BY tracks are usable, but its
  terms ban using a track to advertise anything other than your own work, and the credit must be in
  the video itself. Free API, no key: `https://ccmixter.org/api/query?f=json&lic=by&tags=instrumental&limit=20`.
- **Not for brand or client films**: NoCopyrightSounds (only creators' own videos on social
  platforms; brands and ads need a paid licence) and free Jamendo downloads (personal use only;
  Jamendo Licensing sells online use from 29 EUR a track).

## Sound effects

Try `assets/sounds/kenney/` and `scripts/sfxgen.py` first: both are free of conditions and already on
disk (`sound.md` has the method).

- **Kenney** (kenney.nl/support): CC0 game audio packs (Interface, UI, Impact, Sci-fi, Digital and
  more), commercial use, no credit. 25 sounds already ship in `assets/sounds/kenney/` with their
  licence files. No API: download packs from kenney.nl/assets/category:Audio.
- **Freesound** (freesound.org/help/faq): recorded sounds of every kind, licence per sound:
  CC0 (no conditions), CC BY 4.0 or 3.0 (credit `"<name>" by <user> (https://freesound.org/s/<id>/)
  licensed under CC BY 4.0`), CC BY-NC (never in paid work) and the retired Sampling+ (no ads).
  API with a free key: `GET https://freesound.org/apiv2/search/?query=...&filter=license:"Creative Commons 0" duration:[0 TO 3]&sort=rating_desc&token=KEY`.
  The API is free for non-commercial use only and a key gives 128 kbps previews; the original files
  need the user's login. For a client film, have the user download the picks on the site. Openverse
  (and `archive.py --type audio`) also searches Freesound, without a key.
- **Sonniss GDC game audio bundles** (sonniss.com/gameaudiogdc, licence at
  sonniss.com/gdc-bundle-license): large yearly bundles of professional effects, free, commercial
  use, no credit. Never redistribute them as sound effects (not in a repo, pack or template) and no
  AI training. No API: one big download per year; search the folder by file name.
- **uisfx** (uisfx.com): 936 interface sounds (clicks, toggles, success, loading) in 12 styles,
  audio CC0, code MIT; also an npm package `uisfx`. Pick by cue name.
- **Mixkit and Pixabay** effects: free for commercial use under the site licences above, no credit;
  website download only.
- **ZapSplat** (zapsplat.com): free tier allows commercial use but needs a credit to "ZapSplat",
  gives MP3 only and bans bots. Only if the user has an account and accepts the credit.
- **BBC Sound Effects** (sound-effects.bbcrewind.co.uk/licensing): not for commercial use or social
  uploads under its free RemArc licence, and no AI use; a paid licence is sold per sound. Skip it
  for published films.

## Fonts

Fonts are licensed for making the video (the pixels are yours), not for handing the font files on.
Keep font files out of shared repos unless their licence allows it (OFL does, with its notice).

- **Google Fonts** (fonts.google.com/faq): families under the SIL Open Font License,
  Apache 2.0 or the Ubuntu Font License. Commercial use, logos and any surface, no credit. In
  Remotion use `@remotion/google-fonts`; elsewhere self-host. Each family's licence is in the
  github.com/google/fonts folder name (`ofl/`, `apache/`, `ufl/`); its listing API needs a key, so
  search on the site or through Fontsource.
- **Fontsource** (fontsource.org): the same open fonts and more, packaged for npm. Free API, no
  key: `https://api.fontsource.org/v1/fonts` (every record carries its `license`).
- **Fontshare** (fontshare.com, ITF Free Font License): good display faces, free for commercial
  use including video and logos, no credit. Do not modify the files, pass them on, or offer them as
  a selectable font inside a tool; downloading one for the user's own film is fine. Browse the
  site (no documented API).
- **Velvetyne** (velvetyne.fr, files also at gitlab.com/velvetyne) and **The League of Moveable
  Type** (theleagueofmoveabletype.com): expressive OFL type, commercial use allowed. Velvetyne asks
  you to credit the designer and the foundry.
- **Font Squirrel** (fontsquirrel.com): a mix of licences. Read each font's licence tab; the site
  itself says it cannot guarantee them.

## Search your own footage by words

When the user hands over a folder of shoots, phone clips or event photos, index it once and search it
by description instead of scrubbing. All of these run on the user's machine: nothing is uploaded.

- **Mistral Multimodal Embed** (codename Clipstral, released 30 November 2026): Mistral's open
  model that puts text, photos and short videos in one space, so "a person laughing on stage" finds
  the shot. Code
  (github.com/mistral/mistral-multimodal-embed) and weights
  (huggingface.co/mistralai/Mistral-Multimodal-Embed-1B) are Apache-2.0. Needs Python 3.13+ and
  torch; a one-time 2.5 GB weights download, plus about 1.3 GB for its Python environment. On a Mac
  it runs on the CPU (no Apple GPU path in its code); with an NVIDIA GPU it runs in bfloat16. A video is read
  as 16 frames and it was trained on clips up to about a minute, so split long footage into shots
  first (ffmpeg scene detection, or 10 to 30 s pieces). Not for screenshots or documents full of text.
  Measured on one Mac (Apple M5, 24 GB, CPU, other work running): model ready in about 6 s, indexing
  0.7 s per photo and about 5 s per video clip, then each search 0.1 to 0.8 s; peak memory 8.5 GB.
  Recipe: embed every file once with the README's quick-start code, save the vectors and the file
  list, then for each query embed the words, take the 10 best dot products and show them on a
  contact sheet (`scripts/sheet.py`) for the user to pick.
- **rclip** (github.com/yurijmikhalevich/rclip, MIT): a ready command line for photos only (no
  video), built on an OpenCLIP model. `rclip "a person laughing"` inside the folder. Quickest start
  for a big photo library.
- **open_clip** (github.com/mlfoundations/open_clip, MIT): the CLIP library rclip builds on, if
  you need your own index in code. Each set of pretrained weights has its own licence.
- **By what is said, not what is seen**: transcribe with word times (below), then search the text.

## Transcription with word times

`scripts/words.py` wraps all three; free first.

- **whisper.cpp** (github.com/ggml-org/whisper.cpp, MIT): free and local, fast on Apple Silicon.
  Word times with `-ml 1 -sow`, finer token times with `-dtw <model name>`. The default engine.
- **ElevenLabs** (paid, key): Speech to Text (`POST /v1/speech-to-text`) returns a start and end per
  word; Forced Alignment (`POST /v1/forced-alignment`) lines up a script you already have with the
  audio, the most exact option for captions.
- **Mistral** (paid, key): the current transcribe models give segment times only. Word times come
  only from the older `voxtral-mini-2602`, which is deprecated.
