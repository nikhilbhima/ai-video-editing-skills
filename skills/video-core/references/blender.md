# Blender: photoreal plates

Use Blender for one physical hero object (a keyboard, a bike bell, a teapot, a device) that has to
look real. Never as the whole film. The method that works on a laptop is **plates**: render a
handful of 4K stills (one per state per camera angle), then animate them in the picture engine with a
2D camera, cross-fades between lighting states and hard cuts between object states.

## Contents

- Hardware tiers
- The plates method
- Scene setup that worked
- Lighting keys from below
- Glass with a light inside it
- Built by script, judged at phone size
- Commands
- Gotchas

## Hardware tiers

`doctor.mjs` prints a tier from the chip and RAM:

- **none**: under 8 GB RAM with no strong GPU. Skip 3D; use 2D.
- **eevee-draft**: Apple Silicon under 16 GB, any Intel Mac (Blender stops at 4.5 there), or a PC
  without a GPU of 8 GB or more. EEVEE stills ("plates") only, 16 to 32 samples. A 4K still takes
  about 30 to 50 s on an M1. Frame sequences are out (hours).
- **eevee**: Apple Silicon with 16 GB or more. EEVEE stills and short animated shots.
- **cycles**: M3 Pro or Max, M2 Max class with 18 GB or more, or a PC GPU with 8 GB or more of VRAM.
  Cycles is an option for short shots.

Always render one test still and time it before promising a schedule.

## The plates method

1. Model the object in code (a Python script run by Blender), every part its own object.
2. List the states (keys up, one key held, stage dim, which keys glow) and the cameras (wide, close,
   low corner).
3. Render every state for every camera as a 4K still. 22 stills can serve every beat of two short
   films and take about 15 minutes on an M1.
4. Also export where things are on each still (each key's corners via `world_to_camera_view`) to a
   JSON, so the picture can place labels and glows on the right spot.
5. In the picture, move a 2D camera over the plates, cross-fade lighting states, and hard-cut object
   states. Re-timing is editing JSON, not re-rendering Blender.

## Scene setup that worked

- EEVEE, AgX view transform, "Medium High Contrast" look.
- World: black to the camera, a studio HDRI (Poly Haven, CC0) seen only in reflections (a Light Path
  "Is Camera Ray" mix). Strength 0.06 to 0.22.
- Area lights: a key from the front above, a warm rim behind, a soft top, a weak fill.
- Camera: 36 mm sensor, depth of field, 7 to 9 aperture blades.
- Legends and labels: real system fonts loaded by path, with a fallback on other systems.

## Lighting keys from below

White keys under full light hide any glow. What reads: dim the whole stage (lights and the world
strength) to about a quarter while the product is "on", and put a real point lamp in the key's hole
plus emission on the cap and legends. In a close-up the lamp shows through the cap as a smudge: there,
use cap and rim emission only.

## Glass with a light inside it

For a glass mark on a black stage: extrude the brand's own SVG path (parse it in the script; no
importer needed), give the glass Principled transmission plus an emission driven by a distance falloff
around a point in object space, through a ramp of brand colours, plus a layer-weight term for a thin
rim. The glow stays inside the glass, and moving the point gives each lighting state as a plate. A
letter inlaid in the glass must stand proud of the surface, or the glass's emission paints over it.

In the picture, stack lighting plates with `mix-blend-mode: plus-lighter` and weights that sum to 1
(a true weighted blend), and add a 40 px blurred copy for bloom at 0.3 to 0.85 opacity; stronger bloom
softens the object itself.

To end on the flat logo, have the plates script write the object's box on the plate (left, right,
top, bottom as fractions of the frame) to a small JSON. The picture reads it to scale and move the
stage so the 3D mark lands exactly on the logo's mark, then cross-fades to the flat logo over about
0.3 s while the wordmark comes in.

## Built by script, judged at phone size

The agent drives Blender headless with no clicking and no plugin: it writes a Python script, runs
`blender -b --factory-startup -P costume.py`, renders a sheet, looks at it and fixes what pokes
through. Export one GLB and three.js loads it. What made it work in a public mascot film by @flxrnc
(seven costumes on one mascot, each a file):

- **Same units and pivots as the hero**, authored on its rest pose.
- **Helpers, not a model:** each moving piece gets a pure, closed-form setter in an ES module next to
  the GLB (`setScarfTail(C, swing, lift)`, `setMegaphone(C, raise)` with 0 = held low, 1 = at the
  mouth), so the film animates it from the clock.
- **Clipping designed out with a number:** "never intersecting the face (check numerically)".
- **A turnaround sheet:** front, 3/4, side, back, each helper at 0 and 1, a few expressions. Judge it
  at phone size, where people watch, and fix at most twice.
- Fabric reads as fabric with sheen and fuzz on wool and knit.

Driving a live scene instead, ask before installing either: mcp-for-blender
(github.com/ahujasid/mcp-for-blender, GPL-3.0; it sends anonymous usage data unless
`DISABLE_TELEMETRY=true`) or Blender Lab's own MCP server (projects.blender.org/lab/blender_mcp).
blender-skills (github.com/EL4CTEO/blender-skills, MIT) adds Blender workflow skills. Scenario's
Blender plugin (github.com/scenario-labs/blender-plugin, GPL-3.0) puts generated images, video, 3D and
materials in the viewport; its generations spend Scenario credits.

Without Blender at all: sculta (github.com/wrong-nebula/sculta, formerly Forma, npm `forma-3d`,
GPL-3.0) models hard-surface objects from a script by command line or MCP and exports a GLB for
three.js (`npx -y forma-3d eval --strict --out part.glb part.forma`). It skips the Blender install
for a simple object (a part, a device, a token). GPL: run the tool, never copy its code into a film.
Not tested here yet. For a quick model from a picture, Meshy (meshy.ai) makes GLB files from text or
an image; its free plan's models are CC BY 4.0 (credit Meshy), paid plans are private.

## Commands

```bash
blender -b -P blender/plates.py -- wide --res 3840 --samples 32
blender -b -P blender/look.py -- --res 960 --samples 16      # a quick look-dev still
```

On macOS the binary may be `/Applications/Blender.app/Contents/MacOS/Blender`. Run long renders in the
background and log to a file. Never run two Blenders, or Blender and a render, at once on 8 GB.

## Gotchas

- A press or release must be a hard cut between plates: a cross-fade shows the legend twice.
- To dim the stage, scale the world's strength too, or reflections keep a white object bright.
- After tilting an object, world z no longer marks its top face: pick faces in local coordinates.
- Emission inside a hole alone never reaches past a sub-millimetre gap: add a lamp.
- Blender 5 changed animation to layered actions: fcurve helpers from older tutorials fail. Test one
  key in your Blender version before animating the rest.
