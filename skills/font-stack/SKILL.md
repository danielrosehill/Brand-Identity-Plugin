---
name: font-stack
description: "Build a brand's font stack: heading, body and mono fonts that pair well, weights, fallbacks, font files and CSS."
---

# Font stack

Scripts: `${CLAUDE_PLUGIN_ROOT}/scripts`. Google Fonts only.

1. Start from the `heading` font in `brand.json`. If there is none, run `font-explorer` first or take the
   family the user names.
2. Propose a `body` font, and a `mono` font if the project shows code or data:
   - Body must be readable at 16 px and have 400 and 600 or 700. A plain heading font can also be the body.
   - Pair by contrast (expressive heading, quiet body) with similar x-heights. Avoid two near-identical sans.
   - Cover every script the project uses: check with `fonts.py list --script <script> --search <family>`.
3. If the pairing is open, offer three and show each on a sheet with `fonts.py fetch` and `sheet.py fonts`, as
   in `font-explorer`. Otherwise recommend one.
4. Write `fonts` in `brand.json`: `role`, `family`, `weights` (only those needed, usually two), `use`, and
   `fallback` with one or two system fonts of similar width, ending in a generic, e.g. `["Arial", "sans-serif"]`.
5. Download the files with their licences and write `fonts/fonts.css` (`@font-face` rules and `--font-<role>` variables):
   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/fonts.py" install <brand-folder>
   ```
6. Report the stack, and any warning about a missing licence or weight.
