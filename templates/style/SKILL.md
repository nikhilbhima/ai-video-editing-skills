---
name: your-style-name
description: Use when someone wants <the kind of video, in the words people actually use>. <One sentence on what the agent makes and from what input.> Not for <the nearest style it gets confused with>.
license: MIT
compatibility: Needs the video-core skill, ffmpeg and Python 3.10+ with numpy. <Anything else, for example Node 22+ for Remotion, or macOS for a Swift tool.>
metadata:
  kind: style
  engine: <remotion | hyperframes | python | ffmpeg>
  status: draft
  preview: ""
  example: ""
  learned-from: "<the public film or creator this style was studied from, or 'original'>"
  author: "<your GitHub handle>"
---

# Your style name

One short paragraph: what this film is, what it is best for, and what it is not for.

## Before you start

Read `../video-core/SKILL.md` first. It holds the rules every style follows (ask before installing
or spending, true facts only, check every cut, never post for the user), the plan, the sound and
the finish. If `video-core` is not installed next to this skill, stop and tell the user to run:

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core
```

## What you need from the user

- The inputs this style starts from (footage, photos, a product, a topic).
- The questions to ask, and the default for each when they say "you decide".

## The shape

The film beat by beat, with seconds. Give numbers, not adjectives: length, cut rate, tempo,
when the first big moment lands, how long text holds.

## Steps

1. Numbered, in the order the agent works.
2. Name the script for each step (`../video-core/scripts/<name>` or `scripts/<name>` in this skill).
3. Say what the agent shows the user, and where it waits for a yes.

## Keep and change

- **Keep:** what makes this style itself (for example the cut rate, the paper texture, the beat clock).
- **Change:** what each user makes their own (words, colours, subject, music).

## Checks

The numbers this style must hit before the user sees a cut, on top of the core finish checks.

## Known limits

What this style cannot do yet. When a run finds a new one, add it here in a pull request.

## Learn more

- `references/<topic>.md`: one line on what is inside.
