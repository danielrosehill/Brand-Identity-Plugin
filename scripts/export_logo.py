#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=11", "numpy>=2"]
# ///
"""Make the standard set of logo files from the approved master.

  export_logo.py BRAND_DIR [--holes all|outer] [--tagline] [--logo-scale 0.7]

Reads logo.master (SVG or PNG) from brand.json, and logo.icon if there is one (a compact mark
for squares and favicons when the master is a wide wordmark). Writes logo/final/.
--holes applies to raster masters with a flat background: "all" also clears enclosed areas such
as letter counters, "outer" clears only what connects to the edge.
"""
import argparse, json, tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import svg_tools
from raster import bbox, rasterise, trim_svg
from common import PLUGIN_ROOT, contrast, die, load_brand, norm_hex, rgb, typst


def flat_to_alpha(img, holes):
    """Replace a flat background with transparency, without leaving a fringe on edges."""
    px = np.asarray(img.convert("RGB")).astype(float)
    border = np.concatenate([px[0], px[-1], px[:, 0], px[:, -1]])
    bg = np.median(border, axis=0)
    if np.abs(border - bg).max(axis=1).mean() > 6:
        die("the background is not one flat colour; run: fal_images.py tool remove-background MASTER --out NEW.png")
    dist = np.abs(px - bg).max(axis=2)
    mask = Image.fromarray(((dist <= 10) * 255).astype("uint8"))
    if holes == "outer":
        padded = Image.new("L", (mask.width + 2, mask.height + 2), 255)
        padded.paste(mask, (1, 1))
        ImageDraw.floodfill(padded, (0, 0), 128)
        mask = padded.crop((1, 1, mask.width + 1, mask.height + 1)).point(lambda v: 255 if v == 128 else 0)
    near = np.asarray(mask.filter(ImageFilter.MaxFilter(7))) > 0
    local = np.asarray(Image.fromarray(dist.astype("uint8")).filter(ImageFilter.MaxFilter(7))).astype(float)
    alpha = np.where(near, np.clip(dist / np.maximum(local, 1) / 0.92, 0, 1), 1.0)
    alpha[np.asarray(mask) > 0] = 0
    a = np.maximum(alpha, 1e-3)[..., None]
    colour = np.clip((px - (1 - a) * bg) / a, 0, 255)
    return Image.fromarray(np.dstack([colour, alpha * 255]).round().astype("uint8"), "RGBA")


def art(path, holes):
    """The trimmed artwork on transparency, plus a knocked-out SVG tree when there is one."""
    path, tree = Path(path), None
    if not path.is_file():
        die(f"{path} not found")
    if path.suffix == ".svg":
        tree = svg_tools.load(path)
        svg_tools.knockout(tree)
        with tempfile.TemporaryDirectory() as tmp:
            svg_tools.save(tree, f"{tmp}/k.svg")
            img = rasterise(f"{tmp}/k.svg")
    else:
        img = Image.open(path)
        has_alpha = "A" in img.getbands() and img.getchannel("A").getextrema()[0] < 255
        img = img.convert("RGBA") if has_alpha else flat_to_alpha(img, holes)
    box = bbox(img)
    if not box:
        die(f"{path} is empty once its background is removed")
    return img.crop(box), tree


def tint(img, colour):
    out = Image.new("RGBA", img.size, (*rgb(colour), 255))
    out.putalpha(img.getchannel("A"))
    return out


def place(img, size, bg, scale):
    w, h = size
    k = min(w * scale / img.width, h * scale / img.height)
    small = img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS)
    canvas = Image.new("RGBA", size, (*rgb(bg), 255) if bg else (0, 0, 0, 0))
    canvas.alpha_composite(small, ((w - small.width) // 2, (h - small.height) // 2))
    return canvas


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("brand")
p.add_argument("--holes", choices=["all", "outer"], default="all")
p.add_argument("--tagline", action="store_true", help="set the tagline under the logo on social banners")
p.add_argument("--logo-scale", type=float, default=0.7, help="share of a square the logo may fill")
a = p.parse_args()
root = Path(a.brand).resolve()
brand = load_brand(root)
logo = brand.get("logo") or {}
if not logo.get("master"):
    die("brand.json has no logo.master")
roles = {c["role"]: norm_hex(c["hex"]) for c in brand.get("colors", [])}
light, strong = roles.get("background", "#FFFFFF"), roles.get("primary", "#000000")
reverse = "#FFFFFF" if contrast("#FFFFFF", strong) >= 3 else "#000000"
out = root / "logo/final"
made = []


def write(img, name, **kw):
    path = out / name
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, **kw)
    made.append(name)


full, tree = art(root / logo["master"], a.holes)
icon = art(root / logo["icon"], a.holes)[0] if logo.get("icon") else full
big = full.copy()
big.thumbnail((2400, 2400), Image.LANCZOS)
for name, img in (("logo", big), ("logo-black", tint(big, "#000000")), ("logo-white", tint(big, "#FFFFFF"))):
    write(img, f"transparent/{name}.png")
if tree is not None:
    for name, colour in (("logo", None), ("logo-black", "#000000"), ("logo-white", "#FFFFFF")):
        copy_ = svg_tools.load(root / logo["master"])
        svg_tools.knockout(copy_)
        trim_svg(copy_)
        if colour:
            svg_tools.mono(copy_, colour)
        svg_tools.save(copy_, out / f"svg/{name}.svg")
        made.append(f"svg/{name}.svg")

write(place(icon, (1024, 1024), light, a.logo_scale).convert("RGB"), "square/logo-square.png")
write(place(tint(icon, reverse), (1024, 1024), strong, a.logo_scale).convert("RGB"), "square/logo-square-reversed.png")
write(place(icon, (1024, 1024), None, a.logo_scale), "square/logo-square-transparent.png")
for px in (32, 180, 512):
    write(place(icon, (px, px), None if px == 32 else light, 0.94 if px == 32 else 0.8), f"icons/icon-{px}.png")
write(place(icon, (256, 256), None, 0.94), "icons/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

heading = next((f["family"] for f in brand.get("fonts", []) if f["role"] == "heading"), "Inter")
with tempfile.TemporaryDirectory() as tmp:
    for suffix, img, bg, ink in (("", big, light, strong), ("-reversed", tint(big, reverse), strong, reverse)):
        img.save(f"{tmp}/l.png")
        for name, (w, h) in {"banner-16x9": (1920, 1080), "og-image": (1200, 630)}.items():
            Path(tmp, "d.json").write_text(json.dumps({
                "w": w, "h": h, "bg": bg, "ink": ink, "logo": f"{tmp}/l.png", "ratio": img.width / img.height,
                "font": heading, "tagline": brand.get("tagline", "") if a.tagline else ""}))
            path = out / f"social/{name}{suffix}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            typst(PLUGIN_ROOT / "templates/banner.typ", path, "/", {"data": f"{tmp}/d.json"}, root / "fonts/files", ppi=72)
            made.append(f"social/{name}{suffix}.png")

print(json.dumps({"folder": str(out), "files": made}, indent=1))
if contrast(strong, light) < 3:
    print("warning: the primary colour is under 3:1 on the background colour")
