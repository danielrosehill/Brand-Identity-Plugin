#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=11"]
# ///
"""Numbered comparison sheets, so a choice can be made by number. Output is .png or .pdf.

  sheet.py logos logo/round-1 --out logo/round-1.png
  sheet.py fonts --text "Brand Name" --tagline "Optional line" --fonts-dir fonts/candidates \\
                 --family "Space Grotesk" --family "Fraunces" --out fonts/specimens.png
  sheet.py palettes colors/palettes.json --text "Brand Name" [--logo logo/master.svg] --out colors/palettes.png

palettes.json: [{"id": "1", "name": "Harbour", "colors": [{"role": "primary", "name": "Navy", "hex": "#0B3D91"}, ...],
                 "map": {"#271F5B": "#0B3D91"}}]      "map" recolours the SVG logo for that palette (optional)
"""
import argparse, json, tempfile
from pathlib import Path

import svg_tools
from raster import trim_svg
from common import PLUGIN_ROOT, contrast, ink_on, norm_hex, typst

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="kind", required=True)
g = sub.add_parser("logos")
g.add_argument("folder")
g.add_argument("--columns", type=int, default=5)
f = sub.add_parser("fonts")
f.add_argument("--text", required=True)
f.add_argument("--tagline", default="")
f.add_argument("--fonts-dir", required=True)
f.add_argument("--family", action="append", required=True)
f.add_argument("--weight", type=int, default=700)
f.add_argument("--columns", type=int, default=3)
c = sub.add_parser("palettes")
c.add_argument("palettes")
c.add_argument("--text", required=True)
c.add_argument("--logo")
for s in (g, f, c):
    s.add_argument("--out", required=True)
a = p.parse_args()

with tempfile.TemporaryDirectory() as tmp:
    data = {"kind": a.kind, "columns": getattr(a, "columns", 1)}
    if a.kind == "logos":
        folder = Path(a.folder).resolve()
        manifest = json.loads((folder / "manifest.json").read_text())
        data["items"] = [{"id": k, "label": v["label"], "image": str(folder / v["file"])}
                         for k, v in sorted(manifest.items())]
    elif a.kind == "fonts":
        data |= {"text": a.text, "tagline": a.tagline, "weight": a.weight,
                 "items": [{"id": str(n), "family": fam} for n, fam in enumerate(a.family, 1)]}
    else:
        data |= {"text": a.text, "items": json.loads(Path(a.palettes).read_text())}
        for n, pal in enumerate(data["items"]):
            for col in pal["colors"]:
                col["hex"] = norm_hex(col["hex"])
                col["ink"] = ink_on(col["hex"])
            role = {col["role"]: col["hex"] for col in pal["colors"]}
            pal["bg"] = role.get("background", "#FFFFFF")
            pal["fg"] = role.get("primary", pal["colors"][0]["hex"])
            pal["contrast"] = round(contrast(pal["fg"], pal["bg"]), 1)
            if a.logo:
                tree = svg_tools.load(a.logo)
                svg_tools.knockout(tree)
                trim_svg(tree)
                table = {norm_hex(k): norm_hex(v) for k, v in pal.get("map", {}).items()}
                svg_tools.repaint(tree, lambda h: table.get(h, h))
                pal["image"] = f"{tmp}/{n}.svg"
                svg_tools.save(tree, pal["image"])
    Path(tmp, "data.json").write_text(json.dumps(data))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    typst(PLUGIN_ROOT / "templates/sheet.typ", out, "/", {"data": f"{tmp}/data.json"},
          getattr(a, "fonts_dir", None), ppi=110)
print(json.dumps({"sheet": a.out, "items": len(data["items"])}))
