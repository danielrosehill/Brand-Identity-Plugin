# Brand Identity

Agent skills for giving a side project a brand identity: explore logos, fonts and colours, then turn the decisions
into a guidelines PDF and a folder you can hand to anyone.

## Skills

| Skill | What it does |
| --- | --- |
| `start-brand` | Captures the brief, creates the brand folder and runs the steps in order |
| `logo-concepts` | Generates 20 or so logo ideas on [fal](https://fal.ai), compares them on a numbered sheet, refines the favourites |
| `font-explorer` | Sets the brand name in 20 to 30 Google Fonts on one sheet, or suggests a few |
| `color-explorer` | Compares palettes with the logo recoloured in each |
| `font-stack` | Pairs heading, body and mono fonts; downloads the files and licences; writes the CSS |
| `logo-versions` | Exports square, transparent, black, white, 16:9 banner, link preview, favicon and SVG versions |
| `brand-document` | Typesets the brand guidelines PDF: official logo, hex and RGB values, fonts, usage rules |
| `brand-package` | Bundles the PDF, logos, fonts and colours into one folder and a zip |

Try: "Start a brand identity for my tide-tracking app, and give me 20 logo ideas."

## Requirements

- [uv](https://docs.astral.sh/uv/) and [Typst](https://github.com/typst/typst) 0.14 or later, on Linux or macOS
- A fal API key in `FAL_KEY`, for logo generation, vectorising and background removal only

Twenty drafts with the default model cost about $0.14, and a vector image about $0.08 (list prices, 2026-12-15). Every
batch can be priced first with `--dry-run`, and anything over $1 is refused unless the limit is raised.

## How it works

Each brand is a folder with a `brand.json` that records the decisions. The skills read and update it, and the scripts
in `scripts/` generate everything else from it. The format is in [references/brand-folder.md](references/brand-folder.md),
and the fal models in [references/models.json](references/models.json).

Two details worth knowing when changing the scripts:

- Vector models paint letter counters in the background colour instead of cutting them out. `svg_tools.py knockout`
  turns them into real holes with SVG masks, so one-colour and transparent versions work on any background.
- The Google Fonts CSS API returns complete static TTF files only to non-browser user agents. Typst does not support
  variable fonts well, so `fonts.py` relies on this.

## Installation

```
/plugin install brand-identity --marketplace danielrosehill/Claude-Code-Plugins
```

## Licence

MIT
