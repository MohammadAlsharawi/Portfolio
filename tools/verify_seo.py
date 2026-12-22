"""Static SEO check of the built site:  python tools/verify_seo.py
Checks titles/descriptions, canonical + hreflang, JSON-LD, headings, alt text, internal links and assets."""
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, urljoin
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://mohammad-alsharawi-portfolio.vercel.app"
problems, notes = [], []


class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.h = []; s.cur = None; s.imgs = []; s.links = []; s.meta = {}; s.canon = None; s.alts = {}
        s.ld = []; s._ld = False; s.title = ""; s._t = False; s.lang = s.dir = None; s.refs = []; s.ids = set(); s.robots = None
    def handle_starttag(s, tag, a):
        a = dict(a)
        if a.get("id"): s.ids.add(a["id"])
        if tag == "html": s.lang, s.dir = a.get("lang"), a.get("dir")
        if tag == "title": s._t = True
        if tag == "meta":
            k = a.get("name") or a.get("property")
            if k: s.meta[k] = a.get("content", "")
            if a.get("name") == "robots": s.robots = a.get("content")
        if tag == "link":
            if a.get("rel") == "canonical": s.canon = a.get("href")
            if a.get("rel") == "alternate" and a.get("hreflang"): s.alts[a["hreflang"]] = a["href"]
            if a.get("href") and a.get("rel") in ("stylesheet", "preload", "icon"): s.refs.append(a["href"])
        if tag == "script":
            if a.get("type") == "application/ld+json": s._ld = True
            elif a.get("src"): s.refs.append(a["src"])
        if tag in ("h1", "h2", "h3", "h4"): s.cur = [int(tag[1]), ""]
        if tag == "img":
            s.imgs.append(a); 
            if a.get("src"): s.refs.append(a["src"])
        if tag == "source" and a.get("srcset"): s.refs.append(a["srcset"])
        if tag == "a" and a.get("href"): s.links.append(a)
        if a.get("data-full"): s.refs.append(a["data-full"])
    def handle_endtag(s, tag):
        if tag == "title": s._t = False
        if tag == "script": s._ld = False
        if s.cur and tag == f"h{s.cur[0]}": s.h.append(tuple(s.cur)); s.cur = None
    def handle_data(s, d):
        if s._t: s.title += d
        if s._ld: s.ld.append(d)
        if s.cur is not None: s.cur[1] += d


def parse(path):
    p = P(); p.feed(path.read_text(encoding="utf-8")); return p


def local(ref, base):
    if re.match(r"^(https?:|mailto:|tel:|data:|#|javascript:)", ref): return None
    u = urlparse(ref).path
    if u.startswith("/"): return ROOT / u.lstrip("/")
    return (base.parent / u).resolve()


sm = ET.parse(ROOT / "sitemap.xml").getroot()
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [e.text for e in sm.findall("s:url/s:loc", ns)]
def to_file(url):
    path = urlparse(url).path
    if path.endswith("/"): path += "index.html"
    return ROOT / path.lstrip("/")

pages = {}
for url in locs:
    f = to_file(url)
    if not f.exists(): problems.append(f"sitemap URL has no file: {url}"); continue
    pages[url] = parse(f)
if len(set(locs)) != len(locs): problems.append("duplicate sitemap URLs")

for url, p in pages.items():
    n = url.replace(SITE, "") or "/"
    t = p.title.strip(); d = p.meta.get("description", "")
    if not (20 <= len(t) <= 75): notes.append(f"{n}: title length {len(t)} -> {t}")
    if not (80 <= len(d) <= 175): notes.append(f"{n}: description length {len(d)}")
    if p.canon != url: problems.append(f"{n}: canonical {p.canon} != {url}")
    if p.meta.get("og:url") != url: problems.append(f"{n}: og:url mismatch")
    if not str(p.meta.get("og:image", "")).startswith(SITE): problems.append(f"{n}: og:image not absolute")
    if p.meta.get("twitter:card") != "summary_large_image": problems.append(f"{n}: twitter:card")
    if "noindex" in (p.robots or ""): problems.append(f"{n}: noindex on a sitemap URL")
    h1 = [h for h in p.h if h[0] == 1]
    if len(h1) != 1: problems.append(f"{n}: {len(h1)} h1 elements")
    last = 0
    for lvl, _ in p.h:
        if last and lvl > last + 1: problems.append(f"{n}: heading jump h{last}->h{lvl}")
        last = lvl
    for im in p.imgs:
        if "alt" not in im: problems.append(f"{n}: img without alt attribute {im.get('src')}")
        if not im.get("width") or not im.get("height"): notes.append(f"{n}: img without width/height {im.get('src')}")
    lang = "ar" if "/ar/" in url else "en"
    if p.lang != lang or p.dir != ("rtl" if lang == "ar" else "ltr"): problems.append(f"{n}: lang/dir {p.lang}/{p.dir}")
    if "data-lang" in (ROOT / urlparse(url).path.lstrip("/")).read_text(encoding="utf-8") if not url.endswith("/") else False: problems.append(f"{n}: leftover data-lang")
    # hreflang reciprocity
    for hl, href in p.alts.items():
        other = pages.get(href)
        if not other: problems.append(f"{n}: hreflang {hl} -> {href} not in sitemap"); continue
        if other.alts.get(lang) != url: problems.append(f"{n}: hreflang not reciprocal with {href}")
    # JSON-LD
    try:
        data = json.loads("".join(p.ld)); types = [g["@type"] for g in data["@graph"]]
        ids = {g.get("@id") for g in data["@graph"]}
        if SITE + "/#person" not in ids: problems.append(f"{n}: Person node missing")
        for g in data["@graph"]:
            if g["@type"] == "Person" and not g["url"].startswith(SITE): problems.append(f"{n}: Person url")
        notes.append(f"{n}: JSON-LD ok {types}") if "-v" in sys.argv else None
    except Exception as e:
        problems.append(f"{n}: JSON-LD invalid: {e}")
    # links + assets
    f = to_file(url)
    for a in p.links:
        href = a["href"]
        if href.startswith("http") and not href.startswith(SITE):
            if a.get("target") == "_blank" and "noopener" not in a.get("rel", ""): problems.append(f"{n}: external link without noopener {href}")
            continue
        loc = local(href, f)
        if loc is None:
            if href.startswith("#") and len(href) > 1 and href[1:] not in p.ids: problems.append(f"{n}: dead anchor {href}")
            continue
        if not loc.exists(): problems.append(f"{n}: broken link {href}")
    for ref in p.refs:
        if ref.startswith("data:"): continue
        for r in ref.split(","):
            loc = local(r.strip().split(" ")[0], f)
            if loc is not None and not loc.exists(): problems.append(f"{n}: missing asset {r.strip()}")

for extra in ("404.html", "ar/certifications.html"):
    p = parse(ROOT / extra)
    if "noindex" not in (p.robots or ""): problems.append(f"{extra}: should be noindex")
robots = (ROOT / "robots.txt").read_text()
if f"Sitemap: {SITE}/sitemap.xml" not in robots or "Disallow: /\n" in robots: problems.append("robots.txt")
print(f"{len(pages)} sitemap URLs checked")
for n in notes: print("NOTE", n)
for x in problems: print("FAIL", x)
print("RESULT:", "PASS" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
