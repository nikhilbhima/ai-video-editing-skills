# Contributing

Thank you for helping. This repo grows one style at a time, and every style has to prove itself with
a finished film. This page says how to add one, and what gets merged.

## Two ways to add a style

1. **In this repo.** Your style lives in `skills/<your-style>/`, ships with every install and
   carries your name as its author.
2. **In your own repo.** Host the style yourself and add one line to [COMMUNITY.md](COMMUNITY.md).
   You keep full control and still get listed. This is the fastest way in.

## Adding a style to this repo

1. **Open a style proposal first** (Issues, "Propose a style"). Say what the film is, what it is
   for, which existing style it is closest to and why it is different, and link the film or
   creator it is learned from. Wait for a yes before you build, so no one's work is wasted.
2. **Copy the template:** `templates/style/SKILL.md` into `skills/<your-style>/SKILL.md`. The name
   is lowercase with hyphens and matches the folder.
3. **Write it like the others.** Numbers, not adjectives: length, cut rate, tempo, when the first
   big moment lands. Keep detail in `references/`. Put shared rules in `video-core` only; your style
   links to them.
4. **Make a real film with it.** Use neutral material anyone may see: public-domain archives,
   a made-up product, your own footage. Render it with your skill, start to finish.
5. **Host the preview outside git** (a GitHub release asset, a public video link) and put the link
   in `metadata.preview`. Put the source of your worked example in `metadata.example` (a folder in
   your fork or a repo link). To list the film in `examples/`, run
   `python3 scripts/add_example.py film.mp4 --skill <your-style> --slug <name> --title "<Title>" --url <your link>`:
   it cuts the cover, measures the film and writes its entry; fill in the parts it marks.
6. **Run the checks** and open one pull request for one style:

   ```
   python3 scripts/check.py
   python3 scripts/index.py
   ```

## What gets merged

- A style that makes something none of the others make, shown by its render.
- Every fact on screen is true. Every image, sound and font in the example may be published.
- The creator it learned from is credited by name in `metadata.learned-from` and the text. Their
  face, voice, footage, logo or show name are never copied into a film.
- Any step that costs money says so, and the agent asks before it spends.
- A missing tool or key stops the run with a clear message. It never quietly falls back to
  something worse.
- No video, audio or font files in git. No file over 5 MB.

## What gets closed

- A pull request without a rendered preview.
- A second copy of a style that already exists. Improve that one instead.
- Text written by an agent that no person has read. You may use an agent to help, but a person
  has to have watched the render and written the pull request summary.
- Changes to many styles at once. One style per pull request.

## Fixing or improving an existing style

Small fixes (a wrong number, a broken link, a script bug) can go straight to a pull request. If a
run found something the style cannot do, add it to that style's "Known limits" section.

## Scripts

Shared scripts live in `skills/video-core/scripts/`. A script that only one style needs lives in
that style's `scripts/` folder. Python uses the standard library plus numpy where possible. Add a
check in `tests/` for anything with logic in it.

## Licence

By contributing you agree that your contribution is released under the MIT licence of this repo.
Code you copy from elsewhere must be MIT, Apache-2.0 or BSD, with its licence file kept and a line
added to NOTICE.md.
