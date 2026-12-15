---
name: logo-concepts
description: "Generate 20 or so logo ideas for a brand with fal, compare them on a numbered sheet, refine favourites and set the master logo."
---

# Logo concepts

Scripts: `${CLAUDE_PLUGIN_ROOT}/scripts`. Folder layout: `${CLAUDE_PLUGIN_ROOT}/references/brand-folder.md`.

## Round 1: go wide

1. Write `logo/concepts-1.json` with the number of ideas asked for (default 20):
   `[{"id": "01", "label": "Wave monogram", "prompt": "..."}]`.
   - If the user described the logo, keep their idea in every prompt and vary the execution: composition,
     geometry, line weight, level of abstraction, lettering style.
   - If they did not, spread across monogram, symbol, wordmark, symbol plus name, badge and negative space.
   - Each prompt is one paragraph: the mark, style ("flat vector, solid shapes"), at most three colours,
     "centred on a plain white background, generous margin, no mockup, no shadow". Put any lettering in
     quotes with "reading exactly". For a symbol, say "no text".
   - Do not name other companies' logos or ask for an artist's style.
2. Pick a model from `${CLAUDE_PLUGIN_ROOT}/references/models.json`: `draft` by default. Use any fal
   endpoint the user names.
3. Get the price, tell the user the model and estimate, and wait for a yes unless they already approved it:
   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/fal_images.py" batch logo/concepts-1.json --out logo/round-1 --model draft --dry-run
   ```
4. Run it without `--dry-run`. Batches over $1 also need `--max-usd`. If some fail, run the same command
   again: finished ids are skipped.
5. Make the sheet, look at it, and show it to the user:
   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/sheet.py" logos logo/round-1 --out logo/round-1.png
   ```
   Report misspelt names and broken shapes by number. Name your top three with a reason each.

## Round 2: refine

Write `logo/concepts-2.json` from the user's picks: 4 to 8 variations of each, changing one thing at a time.
Use `--model vector` here, since it returns real SVG paths. The same prompt gives a different drawing on
another model, so when the user wants *that exact image*, vectorise it instead:

```bash
uv run "${CLAUDE_PLUGIN_ROOT}/scripts/fal_images.py" tool vectorize logo/round-1/07.webp --out logo/master.svg
```

## Set the master

1. Copy the approved file to `logo/master.svg` (or `.png`) and set `logo.master` in `brand.json`.
2. If it is a wide wordmark, offer a compact mark for squares and favicons, saved as `logo/icon.svg` and
   set as `logo.icon`.
3. List its colours for the colour step: `uv run "${CLAUDE_PLUGIN_ROOT}/scripts/svg_tools.py" colors logo/master.svg`.

## Notes

- Sends the prompts, and for `tool` the image, to fal. Costs money.
- Generated marks can resemble existing ones. Suggest a reverse image and trademark search before
  commercial use.
