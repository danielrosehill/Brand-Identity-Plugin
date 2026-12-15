#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Typeset the brand guidelines PDF from brand.json and the exported assets.

  build_document.py BRAND_DIR [--template my.typ]

Run export_logo.py and fonts.py install first. A custom template reads the same JSON
(sys.inputs.data); start from templates/guidelines.typ.
"""
import argparse, colorsys, datetime, json, tempfile
from pathlib import Path

from common import PLUGIN_ROOT, contrast, die, ink_on, load_brand, norm_hex, rgb, typst

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("brand")
p.add_argument("--template", default=str(PLUGIN_ROOT / "templates/guidelines.typ"))
a = p.parse_args()
root = Path(a.brand).resolve()
brand = load_brand(root)
final = root / "logo/final"

missing = [m for m, ok in {
    "colors in brand.json": brand.get("colors"),
    "fonts in brand.json": brand.get("fonts"),
    "a color with role primary": any(c["role"] == "primary" for c in brand.get("colors", [])),
    "a font with role heading": any(f["role"] == "heading" for f in brand.get("fonts", [])),
    "a font with role body": any(f["role"] == "body" for f in brand.get("fonts", [])),
    "logo/final (run export_logo.py)": (final / "transparent/logo.png").is_file(),
    "fonts/fonts.css (run fonts.py install)": (root / "fonts/fonts.css").is_file(),
}.items() if not ok]
if missing:
    die("not ready, missing: " + "; ".join(missing))

for c in brand["colors"]:
    c["hex"] = norm_hex(c["hex"])
    c["rgb"] = list(rgb(c["hex"]))
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c["rgb"]))
    c["hsl"] = [round(h * 360), round(s * 100), round(l * 100)]
    c["ink"] = ink_on(c["hex"])
roles = {c["role"]: c["hex"] for c in brand["colors"]}
brand["light"] = roles.get("background", "#FFFFFF")
brand["strong"] = roles["primary"]
brand["reverse"] = "#FFFFFF" if contrast("#FFFFFF", brand["strong"]) >= 3 else "#000000"
pairs = []
for fg in brand["colors"]:
    for bg in brand["colors"]:
        ratio = contrast(fg["hex"], bg["hex"])
        if fg is not bg and ratio >= 3:
            pairs.append({"fg": fg["hex"], "bg": bg["hex"], "text": f"{fg['name']} on {bg['name']}", "ratio": round(ratio, 1),
                          "level": "AAA" if ratio >= 7 else "AA" if ratio >= 4.5 else "Large text only"})
brand["pairs"] = sorted(pairs, key=lambda q: -q["ratio"])[:12]
brand["assets"] = str(final)
brand["files"] = [str(f.relative_to(final)) for f in sorted(final.rglob("*")) if f.is_file()]
brand.setdefault("version", "1.0")
brand.setdefault("date", datetime.date.today().isoformat())

with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "data.json").write_text(json.dumps(brand))
    out = root / "document/brand-guidelines.pdf"
    out.parent.mkdir(exist_ok=True)
    typst(Path(a.template).resolve(), out, "/", {"data": f"{tmp}/data.json"}, root / "fonts/files")
print(json.dumps({"pdf": str(out)}))
