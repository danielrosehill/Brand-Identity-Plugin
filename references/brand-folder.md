# The brand folder and brand.json

Every skill works on one folder per brand, at a path the user chooses (default `./brand/<slug>/`).
`brand.json` holds the decisions; everything else is working files or generated output.

```
<brand>/
  brand.json              decisions: the single source of truth
  logo/concepts-N.json    prompts for round N
  logo/round-N/           generated images + manifest.json (endpoint, prompt, seed)
  logo/master.svg         the approved logo (SVG preferred, PNG accepted)
  logo/icon.svg           optional compact mark, for when the master is a wide wordmark
  logo/final/             exported versions (generated)
  fonts/candidates/       fonts under consideration
  fonts/files/, fonts.css the approved fonts (generated)
  colors/palettes.json    palettes under consideration
  document/               brand-guidelines.pdf (generated)
  dist/                   the shareable folder and zip (generated)
```

```json
{
  "name": "Tidewell",
  "slug": "tidewell",
  "tagline": "Know the water before you go",
  "description": "One or two sentences on what it is.",
  "version": "1.0",
  "brief": {"audience": "...", "personality": ["calm", "precise"], "avoid": ["corporate"]},
  "logo": {"master": "logo/master.svg", "icon": "logo/icon.svg",
           "clear_space": "optional", "min_size": "optional", "donts": ["optional"]},
  "colors": [{"role": "primary", "name": "Deep Water", "hex": "#1F1E59", "use": "Logo and headings"}],
  "fonts": [{"role": "heading", "family": "Nunito", "weights": [700, 800], "fallback": ["Arial", "sans-serif"], "use": "Titles"}]
}
```

- Colour roles: `primary` is required. `background` and `text` are used when present; add `accent`,
  `secondary` and so on as needed. Roles become CSS variable names, so keep them unique and kebab-case.
- Font roles: `heading` and `body` are required (they may be the same family); `mono` is optional.
- `fonts.py install` fills in `stack` and corrects `weights` to those the family has.
- Optional: `date`, and `type_scale` as `[{"name": "Title", "role": "heading", "px": 40}]`.

## Running the scripts

Scripts are in `scripts/` at the plugin root and run with `uv run`. If `${CLAUDE_PLUGIN_ROOT}` is not
set (the skill was read outside an installed plugin), clone
`https://github.com/danielrosehill/Brand-Identity-Plugin` and use that path.
Needs: [uv](https://docs.astral.sh/uv/), [Typst](https://github.com/typst/typst) 0.14+, and `FAL_KEY` for
anything on fal. Linux or macOS.
