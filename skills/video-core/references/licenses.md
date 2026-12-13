# Licences: what can go in a published film

Terms checked in late 2026. Not legal advice: when money or a big brand is involved, the user should
read the provider's terms themselves. Say the relevant line in the plan, once, plainly.

## Engines

- **Remotion**: source-available. Free, including commercial use, for individuals, companies of up
  to 3 people, and non-profits. A company of 4 or more needs a company licence (about $25 a month per
  person who writes Remotion code, including through an agent). An agency that delivers only the MP4
  counts only its own headcount.
- **HyperFrames**: Apache-2.0, no limits. GSAP (its animation library) is free for commercial use.
- **Python and ffmpeg styles**: need no Remotion licence. ffmpeg is free; install it from the OS
  package manager, never bundle it.
- **Blender**: GPL; what you render is yours. **three.js**: MIT.

## Borrowed code

- MIT, Apache-2.0 and BSD code may be copied into a film or a skill, client work included. Keep the
  licence file next to the copied files and a header line in each (source, commit, author, licence);
  for Apache-2.0 also keep its NOTICE file and say what you changed. The film needs no on-screen
  credit. The product-film skill's `parts/` follows this pattern.
- Ideas only, never pasted code: React Bits and Animate UI (their Commons Clause bans redistributing
  ports), Aceternity (no source redistribution), GPL or AGPL code, Remotion's own templates and
  trailer (no open-source licence), and anything under PolyForm Noncommercial (no commercial use at
  all, and these skills make paid films), such as the onetake skill and Anything2Explainer.
- Video Shotcraft: the code is Apache-2.0 (copy a shot with its header and NOTICE); its bundled audio
  is not (tracks and effects its own credits file can't trace): never copy it. Lemo-Opuscar: code
  MIT; its style docs are CC BY-NC 4.0, so keep an adapted style in that film's folder, never in a
  shared skill.
- Ideas only, also: code published with no licence (link to it, copy nothing), prompt galleries
  (prompt-motion.com, Awesome Opus 5.5 Videos: the prompts belong to their creators), and guides
  marked all rights reserved.
- Not in paid films: Shadertoy shaders (CC BY-NC-SA unless the shader says otherwise) and Lordicon's
  free tier (non-commercial).
- A free library sits on top of Remotion's licence, not instead of it.

## Music and sound

- **ElevenLabs** paid plans: commercial use of music and effects, no credit needed. The music terms
  exclude film, TV, radio and games without Enterprise; online launch films and ads are fine. Free
  plan: non-commercial and needs credit.
- **Google Lyria**: Google claims no ownership; every output has an inaudible SynthID watermark.
- **Stable Audio**: commercial, ads allowed.
- **Mixkit, Pixabay**: free for online commercial use, but their files may not be redistributed in a
  tool, template or pack. Some Mixkit clips carry its "Restricted" licence (personal use only), and
  Mixkit music is not cleared for broadcast: read each file's licence line. The user downloads the track; it never goes in a shared repo. Pixabay
  tracks can draw YouTube Content ID claims.
- **Kenney** sound packs (kenney.nl): CC0, no credit needed, and the files may be kept in a repo
  (this skill ships 25 of them in `assets/sounds/kenney/`, with the packs' licence files).
- **UI SFX** (uisfx.com): audio CC0, code MIT; the files may be kept in a repo.
- **Openverse** is a search engine, not a licence: each file keeps its own. Use CC0 or the
  public-domain mark; CC BY only with a credit line the user agrees to; never NC or SA. Jamendo
  results there are often CC BY-SA.
- **earshot**: MIT; its sound bank is code, so what it renders is yours.
- **Freesound**: only CC0 files are free of conditions. Others need attribution or forbid commercial
  use.
- **`@remotion/sfx`** (sound links on remotion.media): `mouseClick`, `whoosh`, `whip`, `uiSwitch`,
  `pageTurn` and `shutterModern` are CC0 (each sound's page says so). `ding` and the meme sounds have
  no clear licence; never use them.
- **`scripts/sfxgen.py`**: synthesized in numpy, so what it makes is yours.
- **Suno, Udio**: no usable API, or not commercial for agents. Don't use.
- **A famous song**: never, even for a "private" cut.
- Effect packs and showcase reels sent by DM come with no licence: don't use them.

## Voices

- **ElevenLabs**: paid plans commercial; the free plan is non-commercial with credit in the title.
- **Mistral TTS**: output belongs to the customer. Use preset voices only; cloning a voice needs that
  person's consent.
- **Chatterbox**: MIT code and weights, so commercial use is fine; every output carries an inaudible
  watermark. Clone a voice only with that person's consent.
- **Breeze TTS 2**: BreezeBlue research and non-commercial licence (its Hugging Face card, checked
  December 2026). Fine for drafts, tests and personal films; for a paid or commercial film, get
  BreezeBlue's permission or re-voice the final lines with Kokoro, Mistral or ElevenLabs.
- **Kokoro**: Apache-2.0; some non-English voices are CC BY (credit them).
- **macOS `say`**: personal, non-commercial only. Never in a published film.
- **Piper's common English voices**: research-only training data. Don't ship.

## Images, video, 3D assets

- AI video and image providers: check the plan the user is on; many free tiers are non-commercial.
- Poly Haven HDRIs and models: CC0.
- Dithering Studio: Apache-2.0; what you export is yours. Dithering someone else's footage does not
  make it yours.
- Real footage of famous people (an archival interview): copyrighted and a takedown risk. Use it only
  on the user's explicit go after you name the risk, credit nothing to them that they didn't say,
  never imply they endorse the product, and mark it in the film's README.
- Public-domain art and footage: museum open-access programmes (the Met, the Cleveland Museum of
  Art, CC0), NASA, the Library of Congress, Wikimedia Commons (check each file's tag), the Internet
  Archive (check the item's mark). List every file with its source page and licence in
  `public/SOURCES.md`. `sources.md` has the wider list.
- **CC BY photos** (much of Wikimedia Commons) are fine in a paid film when every author is credited
  where the film is posted: the post text names each photographer and licence. **CC BY-SA** would put
  the whole film under the same licence once the photo is cut out or changed: keep it out of client
  films.
- **US government films** (for example the FedFlix collection, searchable through Destockd): free, no
  credit asked, but not cleared clip by clip and with no releases for people or trademarks. Open the
  clip's Internet Archive record, confirm it is a US government work or otherwise free, and list it
  in SOURCES.md.
- **Pexels** stock video and photos: free for commercial use, no credit needed; never sell them
  unaltered, never imply the people in them endorse the product, and don't put the files in a shared
  tool or template repo (the film's own repo is fine). List each in SOURCES.md anyway.
- The maker's screen designs and prototypes: theirs; use them with their go.

## Fonts and marks

- Google Fonts and other OFL fonts (Public Sans, Inter) are safe in videos. Apple's SF fonts are
  licensed for UI mockups of Apple platforms; use a free grotesk for titles in a film.
- Other companies' app icons and logos: show them only to say the product works with that app, at a
  normal size, unaltered, never as if they endorse it. Simple Icons glyphs are CC0, but the marks are
  still their owners' trademarks.
- Apple's device bezels are licensed for apps on Apple platforms only: draw your own phone otherwise.
- The product's own brand: the user's.
