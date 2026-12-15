---
name: brand-package
description: "Bundle a brand identity folder and zip: guidelines PDF, logo versions, font files with licences, and colours as CSS and JSON."
---

# Brand package

```bash
uv run "${CLAUDE_PLUGIN_ROOT}/scripts/bundle.py" <brand-folder>
```

It writes `dist/<slug>-brand-identity/` and a zip beside it:

```
<slug>-brand-guidelines.pdf
README.md          contents, colour table, font stacks
logo/              everything from logo/final/
fonts/             font files, licences, fonts.css
colors/            colors.json, colors.css, colors.gpl (GIMP and Inkscape palette)
```

- If it reports something missing or a PDF older than its sources, run the step it names and try again.
- Each run replaces the `dist/` copy, so never edit files there. Explorations and prompts are left out.
- Report the folder and zip paths. Copy the folder elsewhere (a project's `brand/`, a shared drive) only when asked.
