"""Shared helpers: brand.json, colour maths, Typst compilation."""
import json, re, shutil, subprocess, sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
HEX = re.compile(r"^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")


def die(msg):
    sys.exit(f"error: {msg}")


def norm_hex(value):
    m = HEX.match(value.strip())
    if not m:
        die(f"not a hex colour: {value!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h.upper()


def rgb(value):
    h = norm_hex(value)[1:]
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(value):
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
           for c in (v / 255 for v in rgb(value))]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def ink_on(bg):
    """Black or white, whichever reads better on bg."""
    return "#FFFFFF" if contrast("#FFFFFF", bg) >= contrast("#000000", bg) else "#000000"


def load_brand(folder):
    path = Path(folder) / "brand.json"
    if not path.is_file():
        die(f"{path} not found; run the start-brand skill first")
    return json.loads(path.read_text())


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "brand"


def typst(source, output, root, inputs=None, font_path=None, ppi=None):
    if not shutil.which("typst"):
        die("typst is not on PATH: https://github.com/typst/typst#installation")
    cmd = ["typst", "compile", "--root", str(root)]
    for key, value in (inputs or {}).items():
        cmd += ["--input", f"{key}={value}"]
    if font_path:
        cmd += ["--font-path", str(font_path)]
    if ppi:
        cmd += ["--ppi", str(ppi)]
    run = subprocess.run(cmd + [str(source), str(output)], capture_output=True, text=True)
    if run.stderr.strip():
        print(run.stderr.strip(), file=sys.stderr)
    if run.returncode:
        die(f"typst failed on {source}")
