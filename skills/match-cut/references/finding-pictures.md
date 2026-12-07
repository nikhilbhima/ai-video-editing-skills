# Finding the pictures

How to choose what runs through the film, and how to find 60 or so public-domain pictures of it
with their licences and dates kept.

## Contents

- The idea first
- Searching open collections
- Which collections
- How many to find
- Order by date
- Licences

## The idea first

- **Pick a family that tells a story, not a pile of circles.** Circles that run cold to warm and
  end on the Sun make an orange brand mark read as the next warm thing. Wheels in date order make
  5,500 years arrive at a bike brand. Write the order down before searching, then search for each
  stretch of it.
- **For a serious brand, use history and objects, not other companies' logos.** A run of logos
  looks like an ad for a marketplace, and every mark belongs to someone else. If one outside mark
  is truly needed, use only one that is public domain (Wikimedia Commons says so on its file page)
  and log it like any picture.
- **The brand's mark is one more matched cut.** A hard cut, the same circle at the same size, on a
  plain ground. No disc behind it, no glow, no gradient, no wordmark, no morph, no extra animation
  to "reveal" it. It appears the way every other circle did.
- **No intro.** Frame 1 is already the run, and it is the thumbnail. The music starts at its drop.
- **No text on the pictures.** Dates and names make the eye read instead of watch. Keep them in the
  sources log; the post's caption can carry the story.
- **The last frame carries the brand's circle and at most a URL**, held 1.5 s or more. A version
  number, a slogan or a mascot belongs in the post, not the film.

## Searching open collections

`../video-core/scripts/museum.py` searches collections that mark, object by object, that a picture
is free to use, and keeps only those. Every candidate keeps its licence, date and page:

```bash
python3 ../video-core/scripts/museum.py search "cart wheel" "chariot wheel" "spinning wheel" \
  --sources cma,met,wiki --limit 60 --out sources/
uv run --with pillow python3 ../video-core/scripts/museum.py sheet sources/ sources/sheet.jpg   # pick by eye
python3 ../video-core/scripts/museum.py fetch sources/ cma_100001 met_200002                   # only the picks
```

- `search` appends to `sources/candidates.jsonl` and saves a small preview of each candidate.
- `sheet` is a labelled contact sheet of the previews. Look at it yourself, drop anything whose
  circle is cut off, hidden or tiny, and show the user the short list.
- `fetch` downloads full-size originals to `sources/<source>/<id>.<ext>`. Fetch only the picks:
  full-size museum prints are 3,000 px and up.
- Search with several words for one family ("pocket watch", "clock face", "sundial"), and run one
  search per stretch of the order. Generic words ("circle", "round") return noise.

## Which collections

- **Cleveland Museum of Art** (`cma`) is the best source for objects: a CC0 flag and a date on every
  record and prints of about 3,400 px. Its photos of medals and coins often show both faces side by
  side, so one photo gives two circles (`"split": "L"` and `"R"` in `shapelock.py`).
- **The Met** (`met`): only objects marked `isPublicDomain`. Its API is rate limited, so a search
  is slower; `museum.py` pauses between calls.
- **NASA** (`nasa`): planets, the Moon, eclipses, the Sun. US government work, but skip any image
  credited to a third party (`museum.py` does).
- **Wikimedia Commons** (`wiki`): fills the gaps. Keep only CC0 and public-domain files (the
  licence field says which).
- **The Art Institute of Chicago** blocks scripted access, so it is not a source here.

## How many to find

- **Find about 1.5 times the slots** `cutgrid.py` asks for. For 43 slots, aim for 60 to 65 good
  candidates.
- Circle detection throws most photos out. A broad search for circles through history kept 61 of
  about 1,800 candidates. A narrow family cut out onto a plain ground keeps far more: 43 wheels from
  49 fetched.
- Keep spares in the order: when a picture fails to line up, its neighbour in the order takes the
  slot and the story still reads.

## Order by date

- Take the date from the museum's record (`date` in `candidates.jsonl`, from the collection's
  creation date), not from a guess at the picture.
- Sort by the start of the range ("1850 to 1860" sorts as 1850).
- Leave out pieces whose date is a vague span ("2nd to 4th century"): one out of place breaks the
  sense of time moving forward.
- Keep the dates in the sources log, not on screen.

## Licences

Log every picture as you go, in `licenses.md` next to the film: its name in the film, the title,
the institution, the licence (CC0, public domain, PD-US government), the page URL and the date. The
core licence rules are in `../video-core/SKILL.md`. Never use a picture whose licence you could not
read from the record.
