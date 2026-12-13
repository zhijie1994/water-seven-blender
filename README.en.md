# Water Seven · 06:41

[中文](README.md) · [Watch the 10-second film](media/WaterSeven_Moments.mp4) · [Reusable Skill](skills/blender-one-take/SKILL.md) · [File guide in Chinese](docs/08-files.md)

[![The harbour at sunrise](gallery/poster.jpg)](media/WaterSeven_Moments.mp4)

A camera skims the harbour, passes a moored ship, finds an unfinished breakfast and pulls back to reveal the city. This unofficial ONE PIECE fan study documents seven Blender scene revisions, one continuous camera path, a two-machine render and an original instrumental score.

**Free for noncommercial learning and sharing with attribution. No sales or commercial use.** If a technique here saved you a render, a GitHub star is appreciated and entirely optional.

## Try it

1. Download and extract the repository ZIP. Open `index.html` locally for the film, camera tracker and before/after sliders. Open `listen.html` to isolate music, harbour ambience and close effects. The illustrated Chinese handbook is `guide.html`.
2. Copy `skills/blender-one-take` into your project's `.agents/skills` directory, or read the Markdown files directly. The independent one-second exercise uses a rotating cube and no fan art. The default language is Chinese. Ask your assistant to answer in your language.
3. Use Python 3.10+ for the frame tools. From the repository root, run `python -m unittest discover -s tests -v`. These offline checks use tiny temporary PNGs. Rendering requires a local Blender installation. Encoding requires FFmpeg with libx264 and AAC.
4. For each numbered archive, use the repository's Releases section. Check the file against `SHA256SUMS.txt` before opening. Work in a copy and leave automatic script execution disabled.

```text
Use $blender-one-take to plan an eight-second original shot in a mountain weather station.
Move from a rain gauge to the first glimpse of a distant ridge. Give me five test frames
and the failure each should catch. Please reply in English. Do not start rendering yet.
```

## Release assets

| Number | Contents |
|---|---|
| 01 | Standalone workflow, templates, scripts and a one-second Blender practice scene |
| 02 | Editable film scene with five embedded audio strips, survey scene and map |
| 03 | Seven checkpoints, original render project, 122 trial images, nine production notes and an offline contact sheet |
| 04 | Eight independently composed 4K stills |
| 05 | 48 kHz mix and stems, recordings, samples, score events and Python rebuild tools |

The only distributed movie is the 1920 × 1080, 24 fps H.264/AAC edition. The 4K master and full sequence stay out of the downloads. Source Blender projects were checked in 5.2.1 LTS. The scene is designed for exterior photography, with procedural motion. Blender API scene-generation scripts are excluded from this edition.

This project is source-available under a [custom noncommercial license](LICENSE). Credit “Water Seven · 06:41 contributors”, keep the full source repository URL and license notices, and state your changes. No paywalls, paid courses, commercial client work or resale. Independent work and separately licensed third-party material are unaffected.

This is an unofficial fan study. No rights in ONE PIECE are granted. Check the [third-party credits](THIRD_PARTY.md) and all applicable rights before reuse. Original exercises and feedback are welcome. See [how to contribute](CONTRIBUTING.md).
