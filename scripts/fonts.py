#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Find and download Google Fonts (all openly licensed, so they can ship in a brand folder).

  fonts.py list --category "Sans Serif" --limit 40        # by popularity
  fonts.py list --search grotesk
  fonts.py fetch "Space Grotesk" "Fraunces" --weights 700 --out fonts/candidates
  fonts.py install BRAND_DIR      # fonts in brand.json -> fonts/files/ plus fonts/fonts.css
"""
import argparse, json, re, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import die, load_brand

GENERIC = {"Sans Serif": "sans-serif", "Serif": "serif", "Monospace": "monospace",
           "Handwriting": "cursive", "Display": "sans-serif"}


def get(url):
    # A non-browser agent makes the CSS API return whole static TTFs, not woff2 subsets.
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=60) as r:
        return r.read()


def catalogue():
    raw = get("https://fonts.google.com/metadata/fonts").decode()
    return {f["family"]: f for f in json.loads(raw[raw.index("{"):])["familyMetadataList"]}


def fetch(meta, family, weights, italics, out):
    """Download the weights that exist. Returns [(weight, italic, path)]."""
    has = meta["fonts"]
    want = [w for w in weights if str(w) in has]
    if not want:   # nearest available weight, so one-weight display faces still work
        uprights = [int(k) for k in has if k.isdigit()]
        want = [min(uprights, key=lambda k: abs(k - weights[0]))] if uprights else []
    faces = [(0, w) for w in want] + [(1, w) for w in want if italics and f"{w}i" in has]
    axis = ";".join(f"{i},{w}" for i, w in sorted(faces))
    css = get(f"https://fonts.googleapis.com/css2?family={urllib.parse.quote_plus(family)}:ital,wght@{axis}"
              if any(i for i, _ in faces) else
              f"https://fonts.googleapis.com/css2?family={urllib.parse.quote_plus(family)}:wght@"
              + ";".join(str(w) for w in sorted(want))).decode()
    folder = Path(out) / family.replace(" ", "-")
    folder.mkdir(parents=True, exist_ok=True)
    saved = []
    for block in re.findall(r"@font-face\s*{(.*?)}", css, re.S):
        weight = int(re.search(r"font-weight:\s*(\d+)", block)[1])
        italic = "font-style: italic" in block
        path = folder / f"{family.replace(' ', '')}-{weight}{'italic' if italic else ''}.ttf"
        path.write_bytes(get(re.search(r"url\((.*?)\)", block)[1]))
        saved.append((weight, italic, path))
    slug = re.sub(r"[^a-z0-9]", "", family.lower())
    for lic, name in (("ofl", "OFL.txt"), ("apache", "LICENSE.txt"), ("ufl", "UFL.txt")):
        try:
            (folder / name).write_bytes(get(f"https://raw.githubusercontent.com/google/fonts/main/{lic}/{slug}/{name}"))
            break
        except urllib.error.HTTPError:
            continue
    else:
        print(f"warning: no licence file found for {family}; check fonts.google.com")
    return saved


def stack(font, meta):
    fallback = font.get("fallback") or [GENERIC.get(meta["category"], "sans-serif")]
    quote = lambda f: f if re.fullmatch(r"[a-z-]+", f) else f'"{f}"'
    return ", ".join([f'"{font["family"]}"'] + [quote(f) for f in fallback])


def install(brand_dir):
    brand_dir = Path(brand_dir)
    brand, cat = load_brand(brand_dir), catalogue()
    fonts = brand.get("fonts") or die("brand.json has no fonts")
    if unknown := [f["family"] for f in fonts if f["family"] not in cat]:
        die(f"not on Google Fonts: {unknown}")
    need = {}
    for f in fonts:
        need.setdefault(f["family"], set()).update(f.get("weights") or [400, 700])
    css = []
    for family, weights in need.items():
        for weight, italic, path in fetch(cat[family], family, sorted(weights), True, brand_dir / "fonts/files"):
            rel = path.relative_to(brand_dir / "fonts")
            css.append(f'@font-face {{\n  font-family: "{family}";\n  font-weight: {weight};\n'
                       f'  font-style: {"italic" if italic else "normal"};\n  font-display: swap;\n'
                       f'  src: url("{rel}") format("truetype");\n}}')
    for f in fonts:
        f["stack"] = stack(f, cat[f["family"]])
        f["weights"] = sorted(int(w) for w in (f.get("weights") or [400, 700]) if str(w) in cat[f["family"]]["fonts"]) or \
            sorted(int(k) for k in cat[f["family"]]["fonts"] if k.isdigit())[:1]
    css.append(":root {\n" + "\n".join(f"  --font-{f['role']}: {f['stack']};" for f in fonts) + "\n}")
    (brand_dir / "fonts/fonts.css").write_text("\n\n".join(css) + "\n")
    (brand_dir / "brand.json").write_text(json.dumps(brand, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"css": str(brand_dir / "fonts/fonts.css"), "fonts": fonts}, ensure_ascii=False))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="cmd", required=True)
l = sub.add_parser("list")
l.add_argument("--category", choices=GENERIC)
l.add_argument("--search", default="")
l.add_argument("--script", default="latin", help="a script the font must cover, e.g. hebrew, cyrillic")
l.add_argument("--limit", type=int, default=40)
f = sub.add_parser("fetch")
f.add_argument("families", nargs="+")
f.add_argument("--weights", type=int, nargs="+", default=[700])
f.add_argument("--out", required=True)
i = sub.add_parser("install")
i.add_argument("brand")
a = p.parse_args()
if a.cmd == "install":
    install(a.brand)
elif a.cmd == "list":
    rows = [m for m in catalogue().values() if (not a.category or m["category"] == a.category)
            and a.search.lower() in m["family"].lower() and a.script in m["subsets"]]
    for m in sorted(rows, key=lambda m: m["popularity"])[:a.limit]:
        print(f"{m['family']}\t{m['category']}\t{','.join(k for k in m['fonts'] if k.isdigit())}")
else:
    cat = catalogue()
    if unknown := [n for n in a.families if n not in cat]:
        die(f"not on Google Fonts: {unknown}")
    with ThreadPoolExecutor(8) as pool:
        for name, got in zip(a.families, pool.map(lambda n: fetch(cat[n], n, a.weights, False, a.out), a.families)):
            print(f"{name}\t{','.join(str(w) for w, _, _ in got)}")
