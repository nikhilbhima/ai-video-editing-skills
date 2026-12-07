# Sourcing: real pictures, cut out, with their rights

A paper collage is only as good as its pictures. Real archive photos, adverts, maps and documents
carry the film; a generated "old photo" reads as fake the moment a viewer looks closely. This file
covers where pictures come from, what each licence allows, how to cut them out, and how to turn
them into paper pieces.

## Contents

- Where pictures come from
- A search plan
- Rights, file by file
- SOURCES.md
- Cutting out
- Making the pieces
- Folder layout

## Where pictures come from

Best first:

1. **The user's own photos and scans.** Theirs to use; ask what they have before searching.
2. **`../video-core/scripts/museum.py`:** four open collections that state the rights object by
   object, and only free ones are kept: the Cleveland Museum of Art (CC0), the Met (public domain
   flag), NASA (US government work, third-party credits skipped) and Wikimedia Commons (CC0 and
   public domain only, no attribution required).
3. **By hand:** the Library of Congress (loc.gov; many photos say "No known restrictions on
   publication", read each item's rights advisory), the US National Archives (works made by the US federal
   government are public domain; donated items can carry restrictions), Smithsonian Open Access (items marked CC0), the Internet Archive (check each
   item's licence), Wikimedia Commons CC BY files (allowed with a credit, below). museum.py does not
   search these.
4. **Maps:** public-domain scans from the Library of Congress or Commons, or Natural Earth shapes
   (public domain) drawn as paper.
5. **Generated images:** only for textures and abstract grounds (a sky, a paper colour). Never in
   place of a historical photograph. When no real photo exists, the beat goes typographic (a year, a
   quote on a strip) or uses a later real object, labelled as such.

## A search plan

```
python3 -I ../video-core/scripts/museum.py search "safety bicycle" "penny-farthing" \
    "bicycle 1890s street" "women cyclists" --sources cma,met,nasa,wiki --limit 20 --out sources/
python3 -I ../video-core/scripts/museum.py sheet sources/ sources/sheet.jpg --cols 8
python3 -I ../video-core/scripts/museum.py fetch sources/ wiki_Some_file_123 met_400411
```

- Search in the period's own words: "velocipede", "wheelman", "safety bicycle", "tram street 1900".
  Modern words find modern photos.
- Run 3 to 6 queries over all four sources, look at the sheet, and pick 15 to 30 pictures for a 60 s
  film (a scene uses 2 to 5 pieces). Show the user the sheet with your picks marked before fetching
  full size.
- Pick for cutting: the subject large, sharp, not cropped by the photo's edge, on a background that
  differs from it. A busy crowd or a subject in motion blur makes a bad cut-out and a good torn photo.
- Trade cards, adverts and engravings (the Met has many) are often the strongest period images:
  flat, graphic and already on paper.

## Rights, file by file

| The file says | Use it? | What to do |
| --- | --- | --- |
| CC0, Public Domain Mark, US government work | Yes | A row in SOURCES.md |
| Public domain by age (PD-old-70, PD-US-expired) | Yes, check the country | Some Commons files are public domain in the US only. If the user is elsewhere, check that country's term |
| CC BY | Yes, with a credit | The post text names each author and the licence, and SOURCES.md keeps the line |
| CC BY-SA | Personal films only | A cut-out is a changed work that would put the film under the same licence; keep it out of paid and client films |
| NC, ND, "all rights reserved", a news agency or stock credit | No | Find another picture |
| A museum photo of a 3D object | Only if the museum releases it | Cleveland's CC0 flag and the Met's public domain flag cover this; museum.py keeps only those |

- **US works published 95 or more years ago are public domain** (as of 2026, those published in 1930
  or earlier). A front page from 1895 is a fine source. An invented "period newspaper" may not copy a
  real masthead or logo: invent the paper's name.
- **People in old photos:** never caption someone with something the record does not say, and name
  them only when the record names them. Never suggest that a person in a photo endorses anything.
- **Brands in period adverts** are history: show them as found, never as a sponsor of the film.
- The full licence rules (music, voices, fonts, CC BY in paid films) are in
  `../video-core/references/licenses.md`.

## SOURCES.md

One file at the film's root, one row per picture and one per fact, written as you pick, not at the
end:

```
| File | What it shows | Source page | Licence | Credit line | Used at |
| --- | --- | --- | --- | --- | --- |
| pieces/pf-rider.png | a rider on a penny-farthing, about 1900 | commons.wikimedia.org/wiki/File:... | Public domain | none needed | 0:14 |

| Fact in the film | Source |
| --- | --- |
| the year the first safety bicycle went on sale | (a book, an encyclopedia entry or a museum page, with the page) |
```

Every date, number and name the voice says needs a row. A fact with no source gets cut, not softened.

## Cutting out

| Source | Tool | Notes |
| --- | --- | --- |
| A still, on macOS 14+ | `swift ../video-core/scripts/objcut.swift in.jpg cut/in.png` | Apple Vision, any subject (people, bicycles, buildings), about 1 s an image, free |
| A person in moving footage, on a Mac | `../video-core/scripts/cutout.swift` then `cutout.sh` | A transparent ProRes clip; see their headers |
| Any system | `pip install "rembg[cpu,cli]"`, then `rembg i -m isnet-general-use in.jpg out.png` | Try `-m birefnet-general` for finer edges. Check the model's own licence: the `bria-rmbg` weights are non-commercial, keep them out of paid films |
| A person on a plain ground | `npx hyperframes remove-background in.jpg -o out.png` | Runs locally; downloads its model on first use |
| An engraving or line art on white | no cut | Multiply it onto the paper, or clip it as a print (look.md, Cut-outs) |
| The matte fails | a hand mask | Draw a 12 to 30 point polygon around the subject, like scissors, save it as a white-on-black PNG, and pass it with `--mask` |

Check every cut-out before it becomes a piece: lay it over mid grey `#808080` and over the film's
ground at 100%, and look for:

- a halo of the old background along the edge (the paper margin hides 1 to 2 px of it);
- missing thin parts: hands, hat brims, wheel rims, a walking stick held up;
- enclosed holes kept full: Apple Vision keeps whatever is inside (the grass inside a wheel). With
  a paper margin this reads as a scissor cut, which suits the style; cut the hole by hand only when it
  matters;
- old photos with low contrast or motion blur: when the matte wanders, use the whole photo as a torn
  print instead (`--border 0 --edge torn`).

## Making the pieces

`scripts/paper.py` turns a cut-out into a paper piece, and makes strips and grounds. It is seeded:
the same command makes the same file.

```
python3 -I scripts/paper.py cut cut/rider.png pieces/rider.png --width 900 --border 12 --edge cut --tone mono
python3 -I scripts/paper.py cut sources/street.jpg pieces/street.png --width 1400 --border 0 --edge torn --tone mono
python3 -I scripts/paper.py cut sources/advert.jpg pieces/advert.png --width 800 --border 2% --edge cut --tone sepia
python3 -I scripts/paper.py strip pieces/tag-1895.png --size 520x90 --color "#F3EDE0" --sides lr --seed 4
python3 -I scripts/paper.py ground public/ground.png --size 1920x1080 --color "#EFE8DA" --grid dots
```

- **Size:** `--width` = 1.5x the piece's largest width on screen. A piece the camera pushes into
  needs its own larger version for that shot.
- **Border:** 8 px on screen, so `--border` = 8 x (`--width` / width on screen): 12 for a piece shown
  at 600 px from a 900 px file. A % value is a share of the piece's longer side.
- **One tone for the set:** pass the same `--tone` to every photo in a film.
- **Seeds:** change `--seed` per piece so no two torn edges match; keep it fixed between runs.
- **Shadows:** leave `--shadow` off when the engine draws shadows (pieces that land or lift); turn it
  on for pieces that never move, to keep the render fast.
- Each run prints one JSON line. For `cut`, `offset` is where the input's top-left corner sits inside
  the output, so a piece can be placed exactly over the photo it came from (the zoom-through needs
  this).

## Folder layout

```
film/
  SOURCES.md
  sources/          museum.py output: candidates.jsonl, thumbs/, sheet.jpg, full-size files
  cut/              raw cut-outs (RGBA PNG) and hand masks
  pieces/           paper.py output
  public/           what the engine reads: copies of the pieces in use, ground, audio
  src/              the Remotion (or HyperFrames) project
```

Downloads and cut-outs never go into a skill folder or a shared repo: they belong to the film.
