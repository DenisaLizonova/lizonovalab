#!/usr/bin/env python3
"""Generate share pages /news/<slug>/index.html with Open Graph tags for every news item.
Run from repo root after editing news:  python3 tools/build_share_pages.py"""
import json, os, re, subprocess, html, shutil
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://lizonovalab.eu"
src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
i = src.find("const news=[")
j = src.find("\n];", i)
js = src[i:j + 3] + "\nprocess.stdout.write(JSON.stringify(news));"
news = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)

def plain(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t))).strip()

def pct(v, default=50.0):
    m = re.findall(r"(-?\d+(?:\.\d+)?)%", v or "")
    return m
def og_image(m, out):
    im = ImageOps.exif_transpose(Image.open(os.path.join(ROOT, m["src"]))).convert("RGB")
    W, H = 1200, 630
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    px, py = 50.0, 50.0
    pos = (m.get("pos") or "").replace("center", "50%").replace("top", "0%").replace("bottom", "100%").replace("left", "0%").replace("right", "100%").split()
    vals = [float(v.rstrip("%")) for v in pos if v.endswith("%")]
    if len(vals) == 2: px, py = vals
    elif len(vals) == 1: px = py = vals[0]
    x = round((im.width - W) * px / 100); y = round((im.height - H) * py / 100)
    im.crop((x, y, x + W, y + H)).save(out, quality=85)

base = os.path.join(ROOT, "news")
if os.path.isdir(base): shutil.rmtree(base)
for n in news:
    slug = n["id"].removeprefix("news-")
    d = os.path.join(base, slug); os.makedirs(d)
    url = f"{SITE}/news/{slug}/"
    title = plain(n["h"]); desc = plain(n["s"])
    if n.get("imgs"):
        og_image(n["imgs"][0], os.path.join(d, "og.jpg")); img = url + "og.jpg"; alt = plain(n["imgs"][0]["alt"])
    else:
        img = SITE + "/og-image.png"; alt = "Lizoňová Lab logo"
    e = lambda t: html.escape(t, quote=True)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{e(title)} – Lizoňová Lab</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Lizoňová Lab">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(alt)}">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace("/#{n['id']}");</script>
</head><body><p><a href="/#{n['id']}">{e(title)}</a></p></body></html>
"""
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)
print(f"{len(news)} share pages written")
