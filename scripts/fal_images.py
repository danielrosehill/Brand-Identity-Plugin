#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Generate a batch of images on fal, or run one image through a fal tool.

  fal_images.py batch concepts.json --out logo/round-1 --model draft --dry-run
  fal_images.py batch concepts.json --out logo/round-1 --model draft [--max-usd 1]
  fal_images.py tool vectorize logo/round-1/07.png --out logo/master.svg

concepts.json: [{"id": "01", "label": "short name", "prompt": "..."}, ...]
An entry may add "params" to override the model's. Existing ids are skipped, so a
failed batch can be re-run. Needs FAL_KEY in the environment.
"""
import argparse, base64, json, mimetypes, os, time
import urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import PLUGIN_ROOT, die

MODELS = json.loads((PLUGIN_ROOT / "references/models.json").read_text())
EXT = {"image/svg+xml": ".svg", "image/png": ".png", "image/webp": ".webp", "image/jpeg": ".jpg"}


def call(url, body=None, auth=True, tries=5):
    headers = {"User-Agent": "brand-identity-plugin"}
    if auth:
        headers["Authorization"] = f"Key {os.environ['FAL_KEY']}"
    data = None
    if body is not None:
        data, headers["Content-Type"] = json.dumps(body).encode(), "application/json"
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=120) as r:
                return r.read(), r.headers.get_content_type()
        except urllib.error.HTTPError as e:
            # A rejected submit (429) was not queued, so retrying cannot double-bill.
            if e.code == 429 and attempt < tries - 1:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None


def run(endpoint, args, timeout=300):
    job = json.loads(call(f"https://queue.fal.run/{endpoint}", args)[0])
    deadline = time.time() + timeout
    while json.loads(call(job["status_url"])[0])["status"] != "COMPLETED":
        if time.time() > deadline:
            raise RuntimeError(f"timed out; request {job['request_id']} may still finish")
        time.sleep(2)
    result = json.loads(call(job["response_url"])[0])
    image = (result.get("images") or [result.get("image")])[0]
    if not image:
        raise RuntimeError(f"no image in response: {json.dumps(result)[:300]}")
    data, ctype = call(image["url"], auth=False)
    ctype = image.get("content_type") or ctype
    if data.lstrip()[:5] in (b"<svg ", b"<?xml"):
        ctype = "image/svg+xml"
    return data, EXT.get(ctype, ".png"), result.get("seed")


def price(endpoint, fallback):
    """USD per image and where it came from. unit_price 1 is fal's token-billed placeholder."""
    try:
        q = urllib.parse.urlencode({"endpoint_id": endpoint})
        p = json.loads(call(f"https://api.fal.ai/v1/models/pricing?{q}")[0])["prices"][0]
        if p["unit"] == "images":
            return p["unit_price"], "live list price"
        if p["unit"] == "megapixels":
            return p["unit_price"] * 1.05, "live list price at 1024x1024"
    except (RuntimeError, KeyError, IndexError, OSError):
        pass
    if fallback:
        return fallback, f"list price checked {MODELS['checked']}"
    return None, "unknown: see the model page on fal.ai"


def batch(a):
    spec = MODELS["aliases"].get(a.model) or {"endpoint": a.model, "params": {}}
    endpoint, out = spec["endpoint"], Path(a.out)
    concepts = json.loads(Path(a.concepts).read_text())
    ids = [c["id"] for c in concepts]
    if len(set(ids)) != len(ids):
        die("duplicate ids in the concepts file")
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}
    todo = [c for c in concepts if c["id"] not in manifest]
    each, basis = price(endpoint, spec.get("usd"))
    total = None if each is None else round(each * len(todo), 3)
    print(json.dumps({"endpoint": endpoint, "images": len(todo), "skipped": len(concepts) - len(todo),
                      "estimated_usd": total, "basis": basis}))
    if a.dry_run or not todo:
        return
    if total is None and a.max_usd is None:
        die("no price found; check it, then pass --max-usd to go ahead")
    limit = 1.0 if a.max_usd is None else a.max_usd
    if total is not None and total > limit:
        die(f"estimate ${total} is over the ${limit} limit; raise --max-usd once approved")
    out.mkdir(parents=True, exist_ok=True)

    def one(c):
        params = {**spec.get("params", {}), **c.get("params", {}), "prompt": c["prompt"]}
        try:
            data, ext, seed = run(endpoint, params)
        except (RuntimeError, OSError) as e:
            return c["id"], None, str(e)
        (out / f"{c['id']}{ext}").write_bytes(data)
        return c["id"], {"file": f"{c['id']}{ext}", "label": c.get("label", ""), "endpoint": endpoint,
                         "params": params, "seed": seed}, None

    failed = {}
    with ThreadPoolExecutor(a.parallel) as pool:
        for cid, entry, err in pool.map(one, todo):
            if err:
                failed[cid] = err
            else:
                manifest[cid] = entry
                manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print(json.dumps({"saved": len(todo) - len(failed), "failed": failed, "folder": str(out)}))
    if failed:
        raise SystemExit(1)


def tool(a):
    spec = MODELS["tools"][a.name]
    src = Path(a.image)
    uri = f"data:{mimetypes.guess_type(src.name)[0] or 'image/png'};base64,{base64.b64encode(src.read_bytes()).decode()}"
    try:
        data, ext, _ = run(spec["endpoint"], {**spec["params"], "image_url": uri})
    except RuntimeError as e:
        die(str(e))
    out = Path(a.out).with_suffix(ext)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(json.dumps({"endpoint": spec["endpoint"], "file": str(out)}))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="cmd", required=True)
b = sub.add_parser("batch")
b.add_argument("concepts")
b.add_argument("--out", required=True)
b.add_argument("--model", default="draft", help="alias in references/models.json, or any fal endpoint id")
b.add_argument("--dry-run", action="store_true", help="print the estimate and stop")
b.add_argument("--max-usd", type=float, help="refuse a batch estimated above this (default 1)")
b.add_argument("--parallel", type=int, default=5)
t = sub.add_parser("tool")
t.add_argument("name", choices=MODELS["tools"])
t.add_argument("image")
t.add_argument("--out", required=True)
args = p.parse_args()
if not os.environ.get("FAL_KEY"):
    die("FAL_KEY is not set")
(batch if args.cmd == "batch" else tool)(args)
