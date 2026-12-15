"""SVG to pixels through Typst, and trimming an SVG's viewBox to its artwork. Needs Pillow."""
import io, tempfile
from pathlib import Path

from PIL import Image

import svg_tools
from common import typst


def rasterise(svg, size=4096):
    with tempfile.TemporaryDirectory() as tmp:
        _, _, w, h = svg_tools.viewbox(svg_tools.load(svg))
        src, out = Path(tmp, "r.typ"), Path(tmp, "r.png")
        k = size / max(w, h)
        src.write_text(f'#set page(width: {w * k}pt, height: {h * k}pt, margin: 0pt, fill: none)\n'
                       f'#image("{Path(svg).resolve()}", width: 100%, height: 100%)')
        typst(src, out, "/", ppi=72)
        return Image.open(io.BytesIO(out.read_bytes())).convert("RGBA")


def bbox(img):
    return img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()


def trim_svg(tree):
    """Shrink the canvas to the artwork. Call after svg_tools.knockout."""
    with tempfile.TemporaryDirectory() as tmp:
        svg_tools.save(tree, f"{tmp}/t.svg")
        img = rasterise(f"{tmp}/t.svg", 2048)
    box = bbox(img)
    if not box:
        return
    x, y, w, h = svg_tools.viewbox(tree)
    k = max(w, h) / 2048
    x0, y0, x1, y1 = box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1
    tree.set("viewBox", f"{x + x0 * k:g} {y + y0 * k:g} {(x1 - x0) * k:g} {(y1 - y0) * k:g}")
    tree.set("width", f"{(x1 - x0) * k:g}")
    tree.set("height", f"{(y1 - y0) * k:g}")
    tree.attrib.pop("preserveAspectRatio", None)
