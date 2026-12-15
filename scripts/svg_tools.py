#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Inspect and recolour logo SVGs.

  svg_tools.py colors master.svg
  svg_tools.py recolor master.svg --map "#271F5B=#0B3D91" --map "#11ADB7=#FFB000" --out new.svg
  svg_tools.py knockout master.svg --out transparent.svg     # background and counters become holes
  svg_tools.py mono master.svg --color "#FFFFFF" --out white.svg
"""
import argparse, copy, json, re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from common import die, norm_hex

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
SHAPES = {f"{{{NS}}}{t}" for t in ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "text")}
PAINT = ("fill", "stroke", "stop-color")
NAMED = {"white": "#FFFFFF", "black": "#000000"}


def to_hex(value):
    value = value.strip().lower()
    if value in NAMED:
        return NAMED[value]
    if m := re.match(r"rgb\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*\)$", value):
        return "#%02X%02X%02X" % tuple(int(x) for x in m.groups())
    return norm_hex(value) if re.match(r"#([0-9a-f]{3}|[0-9a-f]{6})$", value) else None


def inline_styles(root):
    """Move fill/stroke out of style="" so every paint is an attribute."""
    for el in root.iter():
        keep = []
        for part in filter(None, (s.strip() for s in el.get("style", "").split(";"))):
            key, _, val = part.partition(":")
            if key.strip() in PAINT:
                el.set(key.strip(), val.strip())
            else:
                keep.append(part)
        if "style" in el.attrib:
            el.set("style", "; ".join(keep))


def load(path):
    root = ET.parse(path).getroot()
    inline_styles(root)
    return root


def save(root, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="unicode")


def colors(root):
    return Counter(h for el in root.iter() for k in PAINT if (h := to_hex(el.get(k, ""))))


def repaint(root, fn):
    for el in root.iter():
        for key in PAINT:
            old = to_hex(el.get(key, ""))
            if old:
                el.set(key, fn(old))
        if el.tag in SHAPES and "fill" not in el.attrib:   # SVG's default fill is black
            el.set("fill", fn("#000000"))


def viewbox(root):
    if root.get("viewBox"):
        return [float(v) for v in re.split(r"[\s,]+", root.get("viewBox").strip())]
    return [0, 0] + [float(re.sub(r"[^\d.]", "", root.get(k, "") or "0")) for k in ("width", "height")]


def covers_canvas(el, box):
    """True for a shape whose only points are the canvas corners (a painted background)."""
    x, y, w, h = box
    if el.tag.endswith("}rect"):
        size = (el.get("width", ""), el.get("height", ""))
        return size == ("100%", "100%") or size in ((f"{w:g}", f"{h:g}"), (str(w), str(h)))
    if el.tag.endswith("}path") and not re.search(r"[CcQqSsAaTt]", el.get("d", "")):
        nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", el.get("d", ""))]
        return len(nums) >= 4 and min(nums) <= min(x, y) and max(nums) >= max(w, h) \
            and all(n in (x, y, x + w, y + h) for n in nums)
    return False


def knockout(root):
    """Remove the painted background and cut everything painted in its colour out of what lies
    below it, so letter counters are real holes. Returns the background colour, or None."""
    box = viewbox(root)
    shapes = [el for el in root if el.tag in SHAPES]
    if not shapes or not covers_canvas(shapes[0], box):
        return None
    bg = to_hex(shapes[0].get("fill", ""))
    root.remove(shapes[0])
    drawn = [el for el in root if not el.tag.endswith(("}metadata", "}defs", "}title", "}desc"))]
    below, n = [], 0
    for el in drawn:
        root.remove(el)
        if el.tag in SHAPES and bg and to_hex(el.get("fill", "")) == bg:
            if not below:
                continue
            n += 1
            mask = ET.Element(f"{{{NS}}}mask", {"id": f"hole{n}", "maskUnits": "userSpaceOnUse",
                              **dict(zip(("x", "y", "width", "height"), (f"{v:g}" for v in box)))})
            mask.append(ET.Element(f"{{{NS}}}rect", {**dict(zip(("x", "y", "width", "height"),
                        (f"{v:g}" for v in box))), "fill": "#FFFFFE"}))
            hole = copy.deepcopy(el)
            hole.set("fill", "#000001")
            mask.append(hole)
            group = ET.Element(f"{{{NS}}}g", {"mask": f"url(#hole{n})"})
            group.extend(below)
            root.append(mask)
            below = [group]
        else:
            below.append(el)
    root.extend(below)
    return bg


def mono(root, color):
    """Every paint outside masks becomes one colour. Call after knockout."""
    masks = {id(d) for m in root.iter(f"{{{NS}}}mask") for d in m.iter()}
    for el in root.iter():
        if id(el) in masks:
            continue
        for key in PAINT:
            if el.get(key) and el.get(key) != "none":
                el.set(key, color)
        if el.tag in SHAPES and "fill" not in el.attrib:
            el.set("fill", color)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["colors", "recolor", "knockout", "mono"])
    p.add_argument("svg")
    p.add_argument("--map", action="append", default=[], metavar="OLD=NEW")
    p.add_argument("--color", default="#000000")
    p.add_argument("--out")
    a = p.parse_args()
    tree = load(a.svg)
    if a.cmd == "colors":
        print(json.dumps(colors(tree)))
        raise SystemExit
    if not a.out:
        die("--out is required")
    if a.cmd == "recolor":
        table = {norm_hex(k): norm_hex(v) for k, v in (m.split("=") for m in a.map)}
        if missing := set(table) - set(colors(tree)):
            die(f"not in the SVG: {sorted(missing)}; it has {dict(colors(tree))}")
        repaint(tree, lambda c: table.get(c, c))
    else:
        if knockout(tree) is None:
            print("note: no full-canvas background found; nothing removed")
        if a.cmd == "mono":
            mono(tree, norm_hex(a.color))
    save(tree, a.out)
    print(json.dumps({"file": a.out, "colors": colors(tree)}))
