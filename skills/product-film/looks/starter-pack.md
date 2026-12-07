# Look: starter pack

A labelled list cut on a hard beat, the format many launch films on X borrow: a typed prompt, a
question, a one-word answer, then a fast list of things everyone recognises, each with a deadpan
name, the drop on the first big name, and the product as the last items of the list. No voice.
Nobody pauses and nobody skips: every cut pays a small laugh of recognition.

Measured numbers: `looks/starter-pack.beatmap.json` (every cut, loudness per second, the drop, the
music, the beats).

## When it fits

- The product lives in a world everyone already has pictures for: what people save, watch, spend,
  ride, eat, ship. The list is that world, and the joke is recognising it.
- The audience is online (X, founders, creators). They know the clichés and like being in on them.
- The brand can be a little self-aware. Not for a bank, a medical product or a sombre launch.
- No voice needed, so it works muted; every shot carries its own name.
- Poor fit: a product whose value is one deep demo (`looks/product-launch.md`), or a value film
  (`looks/quote-film.md`). Before you pick this look, ask whether the product needs a list joke or one
  idea carried by a voice: for a product whose story is a value (taste, memory, care), a quote film
  usually wins.

## The shape (30 to 35 s)

| Beat | Seconds (30 s film) | What happens |
| --- | --- | --- |
| Icon | 0 to 0.6 | An icon everyone knows. Use the brand's own mark if it rhymes with a known icon. |
| Prompt | 0.6 to 2.5 | A glowing search or prompt field types the premise, one letter every 1 to 1.5 frames, small sparkles at the caret, the camera pulling back. The words then break apart (letters jump, a colour split) as the next shot comes in. |
| Question | 2.5 to 4.5 | A famous public-domain image, the question typed in two staggered lines, a light that grows into a white flash. |
| Answer | 4.5 to 6.6 | One word, huge, centred, over a strobe of 12 or more pictures (a new one every 1 to 2 frames, one grade for all). Then the word alone on black for about 0.7 s: the only stillness in the film. |
| The list | 6.6 to 13.8 | One item per beat, then per half beat. Each shot is a picture plus its deadpan name. Names are typed when there is time (one letter a frame) and slammed when there is not. The music is quiet and building (about -21 to -12 LUFS a second, against -7 to -8 after the drop). |
| The drop | 13.8 | The beat hits (+11 dB) on the first big name and the list goes on at full speed, the best-known items last. After it, the product's real screens join the list. |
| Lockup | 25 to 27 | The name assembles from scattered letters. |
| The line | 27 to 30 | Small and quiet on black, a light serif, over the music's tail, held 3 s. The joke lands here. |

## The craft

- **Cuts:** 50 in 30 s, median shot 0.33 s, shortest 1 frame, longest 3.1 s (the end card). Every
  cut on a beat or half beat; the strobes on 2-frame steps. Plan them with video-core's
  `beatgrid.py`.
- **A different move for every item:** an iris, a card that slowly grows, a halftone circle with
  tracking labels, a rolling drum of type, a flash with a detection box, a CRT, a picture shrinking
  into a card. Never the same transition twice in a row.
- **Labels:** a neo-grotesk (the brand's sans at 700), white, about 56 to 64 px at 1080p, a soft
  shadow, centred on the subject. Tracking labels are a white box with black text.
- **Grade:** one look per run of shots (mono teal for a strobe, warm for fire, cool for tech), fine
  grain, deep blacks.
- **Music:** an instrumental hard beat around 145 BPM (claps on 2 and 4, syncopated kicks, heavy
  sub, a pitched lead), a quiet sound-designed first half (a sparkle chime, typing, a riser, a
  flash hit), the drop on the first big name, a one-beat stop before a punchline, a low-pass tail
  under the end card. The reference is mastered at -8.5 LUFS; master yours to -14 for X.
- **Sound on every event:** a key click per typed letter, a shutter per strobe frame, a hit per
  flash.

## Keep and change

- **Keep:** the shape, the cut rate, the deadpan labels, the drop at about 13 to 14 s, the line on
  black at the end.
- **Change:** the prompt, the question and the one-word answer come from the product's truth, and
  the list is the product's world. Write the labels as a person would say them, deadpan, no
  adjectives. Two or three winks at the format itself are fun; a whole list of them is a copy.
- **Put the product in.** The reference shows no product. A launch film has to: after the drop,
  keep the list's rhythm and its labels, but put the real screens in, each tracked and named like
  the list items (a tracking box locks onto the button and names it). The product becomes the
  last items of the list.
- **Rights.** The reference uses news footage and famous faces. A company's film can't: a famous
  face implies endorsement. Use public-domain art, NASA and museum CC0 collections (video-core's
  `museum.py`), free-licence stock, the user's own footage, and generic drawings for app-like
  screens (never another company's UI).

## A case: a budgeting app

0 s: a receipt icon. The prompt types "end of the month starter pack". The question, over a
public-domain still life: "Know where your money went?" The answer "NOPE." over a strobe of card
taps. The list: "The coffee you had to have", "Subscription you forgot", "Rent day", "That one
friend who owes you", "Splitting the bill (badly)". The drop on "Payday" at 13.8 s, then faster:
"Group trip spreadsheet", "Online cart at 2 AM", and the app's real screens, each tracked and named:
"The one number that matters", "Subscriptions, found", "Split in two taps". Lockup from scattered
letters; the line on black: "budgeting for people who hate budgeting".

## Learned from

LORE x Unfair.so, "reinventing the launch film meta", a 30 s launch film posted on X. Only the
measured numbers ship here; the film, its frames and its pictures belong to their owners.
