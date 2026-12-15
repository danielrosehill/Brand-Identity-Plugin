---
name: brand-document
description: "Create the brand guidelines PDF with Typst: official logo, colours with RGB and hex values, fonts, usage rules and file list."
---

# Brand guidelines PDF

1. Check `brand.json` is complete: `name`, `description`, `brief`, `logo.master`, `colors` (each with `name`, `hex`,
   `use`) and `fonts` (with `heading` and `body`). Ask about gaps that are the user's to decide; write the `use`
   lines yourself. Optional `logo.clear_space`, `logo.min_size` and `logo.donts` replace the default rules.
2. Run `logo-versions` and `font-stack` step 5 if `logo/final/` or `fonts/fonts.css` is missing or older than the decisions.
3. Build `document/brand-guidelines.pdf`:
   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/build_document.py" <brand-folder>
   ```
   Sections: cover, the brand, logo, colour (hex, RGB, HSL, and readable combinations), typography, files.
4. Render the pages (`pdftoppm -png -r 60`) and look at every one before reporting. Check that the logo stands
   out on the cover, the fonts are the brand's own, and no page holds a stray line.

After a later change, raise `version` in `brand.json` and build again.

For a different design, copy `${CLAUDE_PLUGIN_ROOT}/templates/guidelines.typ` into the brand folder, edit it and
pass `--template`. It reads the same data.

Colours are defined for screens. For print, get CMYK or Pantone values from the printer: an automatic conversion
from RGB is not reliable.
