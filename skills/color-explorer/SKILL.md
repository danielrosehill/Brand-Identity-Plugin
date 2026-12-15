---
name: color-explorer
description: "Try different brand colours: compare palettes on a sheet with the logo recoloured in each, then record hex values and roles."
---

# Colour explorer

Scripts: `${CLAUDE_PLUGIN_ROOT}/scripts`.

1. Get the logo's current colours (SVG master only):
   `uv run "${CLAUDE_PLUGIN_ROOT}/scripts/svg_tools.py" colors logo/master.svg`
2. Write `colors/palettes.json` with 6 to 8 palettes, or the number asked for. Include any colours the user
   named. Make them differ in hue and temperature, not only in shade.
   ```json
   [{"id": "1", "name": "Harbour",
     "colors": [{"role": "primary", "name": "Navy", "hex": "#0B3D91"}, {"role": "accent", "name": "Buoy", "hex": "#FF7A1A"},
                {"role": "background", "name": "Mist", "hex": "#F4F7FB"}, {"role": "text", "name": "Ink", "hex": "#18202E"}],
     "map": {"#271F5B": "#0B3D91", "#11ADB7": "#FF7A1A"}}]
   ```
   `map` goes from each logo colour to its replacement. Leave the logo's background colour out of it.
3. Make the sheet (leave out `--logo` for a PNG master, and the name is shown in the primary colour):
   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/sheet.py" palettes colors/palettes.json --text "Brand Name" \
     --logo logo/master.svg --out colors/palettes.png
   ```
4. Look at it and show it with a recommendation. The sheet prints primary-on-background contrast: under
   3:1 is too weak for a logo, under 4.5:1 for text.
5. Record the chosen `colors` in `brand.json`, each with `role`, `name`, `hex` and `use`.
6. If the colours changed, recolour the master, and the icon if there is one. Keep the old file:
   ```bash
   cp logo/master.svg logo/master-original.svg
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/svg_tools.py" recolor logo/master-original.svg --map "#271F5B=#0B3D91" --out logo/master.svg
   ```
   A PNG master has to be vectorised first (`logo-concepts`) or regenerated in the new colours.
