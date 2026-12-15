---
name: font-explorer
description: "Show a brand name in 20 to 30 fonts on a numbered specimen sheet, or suggest fonts that suit the brand. Uses Google Fonts."
---

# Font explorer

Scripts: `${CLAUDE_PLUGIN_ROOT}/scripts`. Google Fonts only, because the licences allow the files to ship in
the brand folder. If the user wants a commercial font, say that it needs a licence and a manual install.

1. Choose the candidates. Default 24; about 6 when the user asked for suggestions only.
   - Match the brief's personality, and spread across clearly different styles: geometric, humanist and
     grotesque sans, old-style and high-contrast serif, slab, rounded, display.
   - Include less familiar families, not only the most popular. Browse with:
     ```bash
     uv run "${CLAUDE_PLUGIN_ROOT}/scripts/fonts.py" list --category "Sans Serif" --limit 80
     ```
     Other categories: `Serif`, `Display`, `Monospace`, `Handwriting`. Use `--script hebrew` (or another
     script) when the name is not in Latin letters.
2. Download them: `uv run "${CLAUDE_PLUGIN_ROOT}/scripts/fonts.py" fetch "Space Grotesk" "Fraunces" --weights 700 --out fonts/candidates`
   A family without that weight gets its nearest one.
3. Make the sheet, with families in the order you want them numbered. Keep the name's real capitalisation.
   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/sheet.py" fonts --text "Brand Name" --tagline "Tagline" \
     --fonts-dir fonts/candidates --family "Space Grotesk" --family "Fraunces" --out fonts/specimens.png
   ```
4. Look at it. Show it to the user with your top three and why, judging this name's letters in particular.
5. Record the choice as the `heading` font in `brand.json`. The rest of the stack is skill `font-stack`.
