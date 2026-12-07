# Folder layout (no MCP)

When no reference-library MCP server is connected, the library is a plain folder in the user's
workspace, handled by `scripts/refs.py`. Nothing else is needed: no account, no database, no key.

## The tree

```
ref-library/
  index.json                 every reference: id, title, url, style, note, added, studied
  clipping/
  launch-films/
    012/                     made when reference 12 is studied, not when it is saved
      <video-id>.mp4         the download (never in git, never in a film)
      <video-id>-sheet.jpg   the contact sheet from study.py
      sub.en.vtt             captions, when they were enough to read
      notes.md               what you measured, with numbers
  animations/
  story-edits/
  tools/
  findings/
    2026-03-14.md            one file per study (study-loop.md, step 5)
```

- The library lives in the folder the user makes videos in, never inside the skills repo.
- `refs.py add` makes the style folder. The study folder `<style>/<id>/` (the id padded to three
  digits) is made by `study.py` when you pass it as the output folder; `refs.py` prints its path.
- `notes.md` holds the raw measurements for one reference. The lessons that came out of it go to
  the style skill and the findings file, not here.

## index.json

```json
{
  "version": 1,
  "refs": [
    {
      "id": 12,
      "title": "24 s launch reel for a note-taking app",
      "url": "https://x.com/<handle>/status/<id>",
      "style": "launch-films",
      "note": "the drop at 11 s\nfolded into product-film, The shape",
      "added": "2026-03-02T09:14:05+00:00",
      "studied": "2026-03-14T17:40:12+00:00"
    }
  ]
}
```

| Field | What it holds |
| --- | --- |
| `id` | A number that never changes or gets reused. Findings files and notes cite it as [12] |
| `title` | A real title, from reading the post or page. Built from the URL when none was given |
| `url` | The link with share and tracking parameters removed, or a local file path |
| `style` | The style folder, lowercase with hyphens (`Launch films` becomes `launch-films`) |
| `note` | Why the user saved it, in their words; `done --note` adds lines below it |
| `added` | When it was saved, local time with its offset |
| `studied` | When it was marked studied (or looked at and skipped), else `null` |

`refs.py since` compares the date part of `added`, so a reference saved late in the evening counts
for that day in the user's own time.

The file is plain JSON, and editing it by hand is fine: fix a title, move a reference to another
style (move its study folder too), or take one out the user asked to remove. Keep the ids as they
are; findings files point at them. If the file will not parse, `refs.py` stops and leaves it alone
rather than overwrite it.

## Styles

A style is a look the user wants to learn, not a platform. Start with these five and add more as
the user saves things that fit none of them:

| Folder | What goes in it | Usually feeds |
| --- | --- | --- |
| `clipping` | Short vertical clips cut from talks, podcasts and interviews | talk-clips |
| `launch-films` | Product, app and feature launch films | product-film |
| `animations` | Motion graphics, kinetic type, 3D, art made in code, match cuts | product-film, match-cut |
| `story-edits` | Films that tell a story from footage, archive photos or event photos | paper-collage, event-recap |
| `tools` | Repos, apps and models worth trying | video-core's tools list |

Name a new style for what the film does ("screen-demos", "quote-films"), in two words or fewer.

## Findings files

One Markdown file per study, named by the study's date, in `ref-library/findings/`. The form is in
`study-loop.md` (Example findings file). The newest file's date is where the next read-back starts,
so a study that is not written down will be offered again.

## Keeping downloads out of git

If the workspace is a git repo, keep the index, notes and findings, and leave the media out. Add
this to its `.gitignore`:

```
ref-library/**/*.mp4
ref-library/**/*.webm
ref-library/**/*.mkv
ref-library/**/*.mov
ref-library/**/*.m4a
ref-library/**/*.wav
ref-library/**/*-sheet.jpg
```

Downloads are for study only. Delete a reference's media when its study is written, if disk is
short; the sheet and `notes.md` keep the numbers.

## Moving to an MCP library later

| Folder | Reference-library MCP |
| --- | --- |
| A style folder | A project (or one tag inside a single project) |
| An entry in `index.json` | A save |
| `note` | The user's own note or "why" on the save |
| `refs.py add` | Save a link into the project, with the note as the "why" |
| `refs.py since` | The "changed since a date" tool, or the project's saves newest first |
| `studied` | The findings files; a "studied" tag on the save only if the user says yes |

To move, save each entry's URL into the matching project with its note, after the user says yes
to the list (it is more than 5 changes to their library). Keep `ref-library/findings/` where it
is: it is the study history either way.
