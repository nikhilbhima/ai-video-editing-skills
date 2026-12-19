# AI Video Editing Skills

> **This repo has moved.** The new version is one skill file that works with any AI agent:
> **[nikhilbhima/ai-video-editor](https://github.com/nikhilbhima/ai-video-editor)**. This one stays here, read-only.

<a href="examples/README.md"><img src="examples/reel.webp" width="100%" alt="Moments from six films made with these skills: a product launch, a UI story, a hype trailer, a match cut, a 3D world and a starter pack"></a>

Every film above was made by an AI agent following these skills. [Watch them all](examples/README.md).

Video skills for your AI agent. Pick a style, bring your footage, photos or idea, and your agent
makes the film: the cut, the motion, the music and sound, and a check of every frame before you
see it.

Works with Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and any other agent that reads
[Agent Skills](https://agentskills.io).

## Install

```
npx skills add nikhilbhima/ai-video-editing-skills
```

That installs every skill. To pick only what you need, name them (always keep `video-core`):

```
npx skills add nikhilbhima/ai-video-editing-skills --skill video-core --skill talk-clips
```

As a Claude Code plugin:

```
/plugin marketplace add nikhilbhima/ai-video-editing-skills
/plugin install ai-video-editing@ai-video-editing-skills
```

To update, run the same `npx skills add` line again.

## Use

Open your agent in a folder and say what you want, in your own words:

> cut three vertical clips from this podcast episode, the best moments, with captions

> make a paper collage explainer, 45 seconds, on how the bicycle changed cities

> make a 30 second launch film for my app for X

> match cut circles through history, ending on our logo, on a fast beat

> film my agent running this workflow and make it a 25 second demo

> make a recap film from the photos in this folder, our meetup last night

## Skills

<!-- skills:start -->
| Skill | What it makes | Engine | Preview |
| --- | --- | --- | --- |
| [`video-core`](skills/video-core/SKILL.md) | Use first for any video an agent makes, such as a launch film, product or feature video, talk clip, explainer, event recap, match cut or screen demo. |  | (shared) |
| [`video-references`](skills/video-references/SKILL.md) | Someone wants to save video references (X posts, reels, films, repos, tools) into folders by style, asks what they saved since a date, or wants their saved references studied and the lessons folded into a style skill with credit. |  | (shared) |
| [`event-recap`](skills/event-recap/SKILL.md) | Someone wants a recap film, highlight reel or aftermovie of an event from its photos (a hackathon, meetup, conference, workshop or launch night). | python | coming soon |
| [`match-cut`](skills/match-cut/SKILL.md) | Someone wants a match cut film, one shape through many worlds. | python | [watch](https://github.com/nikhilbhima/ai-video-editing-skills/releases/download/examples/match-cut-circles.mp4) |
| [`paper-collage`](skills/paper-collage/SKILL.md) | Someone wants a Vox-style paper collage explainer, a "paper cut-out" or "collage animation" video about a history, a place, an invention or an idea. | remotion | coming soon |
| [`product-film`](skills/product-film/SKILL.md) | Someone wants a launch film, product video, feature video, promo, trailer, teaser, app or SaaS launch animation, redesign or new look film, site hero loop, B2B product animation or a "starter pack" launch film for X, LinkedIn or Product Hunt. | remotion | [watch](https://github.com/nikhilbhima/ai-video-editing-skills/releases/download/examples/product-launch.mp4) |
| [`screen-demo`](skills/screen-demo/SKILL.md) | Someone wants a video of software really running on screen, such as an AI agent doing a job, a CLI or terminal workflow, a "how I do X now" before-and-after, or a proof-of-work explainer that walks a method step by step with a number and a cost on every step. | ffmpeg, remotion | [watch](https://github.com/nikhilbhima/ai-video-editing-skills/releases/download/examples/screen-demo-agent.mp4) |
| [`talk-clips`](skills/talk-clips/SKILL.md) | Someone wants a short vertical clip cut from a podcast, talk, interview, webinar or recorded video call ("clip this episode", "make a Short or Reel from this talk", captions over a speaker). | ffmpeg, python | coming soon |
<!-- skills:end -->

## Examples

<a href="examples/README.md#product-launch"><img src="examples/posters/product-launch.jpg" width="32%" alt="Product launch film"></a>
<a href="examples/README.md#circles"><img src="examples/posters/match-cut-circles.jpg" width="18%" alt="Match cut of circles"></a>
<a href="examples/README.md#an-agent-grabs-a-clip"><img src="examples/posters/screen-demo-agent.jpg" width="32%" alt="Screen demo of an AI agent"></a>

Finished films with the numbers behind each: [examples](examples/README.md).

## How it works

1. **Checks your machine** (chip, memory, what is installed) and installs nothing yet.
2. **Asks a few questions**: what it is for, where it will play, how long, a film you love. Say
   "you decide" to any of them.
3. **Pitches two or three ideas** in one sentence each and waits for your pick.
4. **Shows the plan**: the beats second by second, the look, every tool it will use, free or
   paid, what it would install and what it would cost. It waits for your yes.
5. **Makes the film**: music first, then voice if there is one, then the picture, cut to the music.
6. **Checks every cut** with stills, a motion check and sound measurements, and fixes what is wrong
   before you see it.
7. **Hands you the files**: one for X, one for your site, a cover image. Give notes and it makes the
   next cut.

It never posts anything for you, never spends money without a yes, and never asks you to paste a
key into the chat.

## What it uses

Free by default, paid only if you say so.

- **Picture:** [Remotion](https://www.remotion.dev) for motion-graphics styles, ffmpeg and Python
  for the cut, browser-free styles. Remotion is free for individuals and companies of up to 3
  people; larger companies need a [Remotion company licence](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md).
  [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) is the alternative engine.
  Styles marked `ffmpeg` or `python` need no Remotion licence.
- **Sound:** music, effects and voice from ElevenLabs, Mistral, Google or Fish Audio if you have a
  key; otherwise free tracks, CC0 effects (a set from [Kenney](https://kenney.nl) is included),
  effects made in code, and a free voice that runs on your computer (Breeze on an Apple silicon Mac,
  where you describe the voice in words; Kokoro anywhere else).
- **Generated pictures and clips (optional, paid):** [fal](https://fal.ai) or [treg](https://treg.to)
  for most image and video models on one key (Nano Banana, GPT Image, FLUX, Kling, Veo, Seedance)
  and Topaz upscaling, or FLUX free on a Mac with 16 GB. The agent shows the cost and asks first, and never generates UI,
  text or logos.
- **Apple built-ins on a Mac, free and local:** cutting a person out of footage, finding and
  centring faces, voice isolation and 4x upscaling.
- **Footage and pictures:** public-domain and openly licensed archives, museums and stock libraries,
  listed with their licences in
  [`skills/video-core/references/sources.md`](skills/video-core/references/sources.md).
- **References:** a folder of films you like, or a reference-library app through MCP. See
  [`video-references`](skills/video-references/SKILL.md).

## Add a style

Styles are open to everyone. Each style is one folder with a style file, its own scripts and a
rendered preview, so anyone can see what it makes before they install it. Read
[CONTRIBUTING.md](CONTRIBUTING.md) to propose one, or list a style you host in your own repo in
[COMMUNITY.md](COMMUNITY.md).

## Licence

MIT. Third-party code, sounds and credits are listed in [NOTICE.md](NOTICE.md). This project is not
affiliated with any tool it mentions.
