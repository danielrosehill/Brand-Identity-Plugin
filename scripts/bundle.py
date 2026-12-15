#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Collect the finished identity into one folder and a zip: dist/<slug>-brand-identity/.

  bundle.py BRAND_DIR

The folder is generated, so each run replaces it. Explorations are left out.
"""
import argparse, json, shutil
from pathlib import Path

from common import die, load_brand, norm_hex, rgb, slugify

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("brand")
root = Path(p.parse_args().brand).resolve()
brand = load_brand(root)
need = [root / "document/brand-guidelines.pdf", root / "logo/final", root / "fonts/files", root / "fonts/fonts.css"]
if missing := [str(n.relative_to(root)) for n in need if not n.exists()]:
    die(f"not ready, missing: {missing}")
newer = [f for f in (root / "brand.json", *(root / "logo/final").rglob("*")) if f.stat().st_mtime > need[0].stat().st_mtime]
if newer:
    die("the PDF is older than brand.json or the logo files; run build_document.py again")

slug = brand.get("slug") or slugify(brand["name"])
out = root / "dist" / f"{slug}-brand-identity"
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
shutil.copy(need[0], out / f"{slug}-brand-guidelines.pdf")
shutil.copytree(need[1], out / "logo")
shutil.copytree(need[2], out / "fonts/files")
shutil.copy(need[3], out / "fonts/fonts.css")

colors = [{"role": c["role"], "name": c["name"], "hex": norm_hex(c["hex"]), "rgb": rgb(c["hex"])} for c in brand["colors"]]
(out / "colors").mkdir()
(out / "colors/colors.json").write_text(json.dumps(colors, indent=2, ensure_ascii=False) + "\n")
(out / "colors/colors.css").write_text(":root {\n" + "".join(f"  --color-{c['role']}: {c['hex']};\n" for c in colors) + "}\n")
(out / "colors/colors.gpl").write_text(f"GIMP Palette\nName: {brand['name']}\n#\n" + "".join(
    "%3d %3d %3d\t%s\n" % (*c["rgb"], c["name"]) for c in colors))

lines = [f"# {brand['name']} brand identity", ""]
if brand.get("tagline"):
    lines += [brand["tagline"], ""]
lines += [f"Start with `{slug}-brand-guidelines.pdf`.", "", "| Folder | Contents |", "| --- | --- |",
          "| `logo/svg/` | Vector logo (only when the master is an SVG) |" if (out / "logo/svg").is_dir() else None,
          "| `logo/transparent/` | Full colour, black and white on transparency |",
          "| `logo/square/` | 1024 x 1024 |", "| `logo/social/` | 1920 x 1080 banner, 1200 x 630 link preview |",
          "| `logo/icons/` | Favicon and app icons |", "| `fonts/` | Font files, licences and `fonts.css` |",
          "| `colors/` | JSON, CSS variables, GIMP/Inkscape palette |", "", "| Colour | Hex | RGB |", "| --- | --- | --- |"]
lines += [f"| {c['name']} ({c['role']}) | `{c['hex']}` | {', '.join(map(str, c['rgb']))} |" for c in colors]
lines += ["", "| Type | Font stack |", "| --- | --- |"] + [f"| {f['role']} | `{f['stack']}` |" for f in brand["fonts"]]
(out / "README.md").write_text("\n".join(x for x in lines if x is not None) + "\n")
archive = shutil.make_archive(str(out), "zip", out.parent, out.name)
print(json.dumps({"folder": str(out), "zip": archive, "files": sum(f.is_file() for f in out.rglob("*"))}))
