---
name: logo-versions
description: "Export a final logo as square, transparent, black, white, 16:9 social banner, link preview, favicon and SVG versions."
---

# Logo versions

Needs `logo.master` in `brand.json`, and `colors` for the backgrounds (otherwise white and black are used).

```bash
uv run "${CLAUDE_PLUGIN_ROOT}/scripts/export_logo.py" <brand-folder> [--tagline] [--holes outer] [--logo-scale 0.7]
```

It writes `logo/final/`:

| Folder | Files |
| --- | --- |
| `transparent/` | full colour, black and white PNG, trimmed, 2400 px on the long side |
| `svg/` | the same three as vectors, when the master is an SVG |
| `square/` | 1024 x 1024 on the background colour, reversed on the primary colour, and transparent |
| `social/` | 1920 x 1080 banner and 1200 x 630 link preview, each also reversed |
| `icons/` | 32, 180 and 512 px PNG, and `favicon.ico` |

Then open the transparent, square and banner files and check them:

- **White patches inside letters** on the reversed versions: the counters were not cleared. With an SVG this means
  they are painted in a colour other than the background; recolour them to match it and run again.
- **White details that vanished** from a PNG master: run again with `--holes outer`.
- **"background is not one flat colour"**: cut it out first, set the result as the master, and run again.
  This sends the image to fal and costs a small fee.
  `uv run "${CLAUDE_PLUGIN_ROOT}/scripts/fal_images.py" tool remove-background logo/master.png --out logo/master-cutout.png`
- **Tiny logo in the square files**: the master is a wide wordmark. Set a compact `logo.icon`.
- **A one-colour version that became a blob**: parts that were told apart only by colour have merged. Tell the
  user; the mark needs a gap between those parts.

Use `--tagline` only if the tagline in `brand.json` is approved. For another size, place the transparent PNG on
a canvas of that size.
