"""Build the FlightBridge site into dist/.

Python 3 standard library only. Run: python3 build.py

- src/static/  is copied as is (CSS, fonts, images, _headers, favicons).
- src/pages/*.html each start with a front matter block:
      ---
      path: /platform/
      title: The platform
      description: One sentence for search results and link previews.
      ---
  The body is dropped into src/layout.html.
- sitemap.xml and robots.txt are generated from the pages.
"""
import json
import re
import shutil
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
SITE = "https://flight-bridge.com"
BRAND = "FlightBridge"
CONTACT_EMAIL = "owner@flight-bridge.com"  # provisional, see docs/ai/DECISIONS.md

NAV = [
    ("Platform", "/platform/"),
    ("For agencies", "/agencies/"),
    ("About", "/about/"),
    ("Contact", "/contact/"),
]

# Values that pages and the layout can use as {{name}}.
TOKENS = {
    "email": CONTACT_EMAIL,
    "mailto": f"mailto:{CONTACT_EMAIL}?subject=FlightBridge%20partnership",
    "year": "2026",
}


def read_page(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"{path}: missing front matter")
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if line.strip())
    for key in ("path", "title", "description"):
        if key not in meta:
            raise SystemExit(f"{path}: front matter needs {key}")
    if not re.fullmatch(r"/([a-z0-9-]+/)*", meta["path"]):
        raise SystemExit(f"{path}: path must look like /name/ (got {meta['path']!r})")
    return meta, text[m.end():]


def fill(text, values):
    def sub(m):
        key = m.group(1)
        if key not in values:
            raise SystemExit(f"unknown token {{{{{key}}}}}")
        return values[key]

    return re.sub(r"\{\{(\w+)\}\}", sub, text)


def flaps(text):
    """Split-flap characters: one cell per character, read as a whole by screen readers."""
    cells = "".join(f'<span class="flap">{escape(c)}</span>' for c in text)
    return f'<span class="flaps" aria-hidden="true">{cells}</span><span class="visually-hidden">{escape(text)}</span>'


def departure_board():
    """The home page board, built from src/data/departures.json (real sent deal emails)."""
    data = json.loads((SRC / "data" / "departures.json").read_text())
    rows = []
    for r in data["rows"]:
        sent = date.fromisoformat(r["sent"])
        sent_label = f"{sent:%b} {sent.day}"
        rows.append(f"""        <tr>
          <td class="b-city">{escape(r["city"])}</td>
          <td class="b-code">{flaps(r["code"])}</td>
          <td class="b-airline">{escape(r["airline"])}</td>
          <td class="b-fare">{flaps(f"${r['fare']}")}</td>
          <td class="b-status"><span class="status-dot" aria-hidden="true"></span>Sent {sent_label}</td>
        </tr>""")
    return "\n".join(rows)


def nav_links(current):
    out = []
    for label, url in NAV:
        here = ' aria-current="page"' if url == current else ""
        out.append(f'<a href="{url}"{here}>{label}</a>')
    return "\n        ".join(out)


def render(layout, meta, body):
    path = meta["path"]
    # The home page title is written in full; other pages get " | FlightBridge".
    title = meta["title"] if path == "/" else f"{meta['title']} | {BRAND}"
    values = dict(TOKENS)
    values.update(
        title=escape(title),
        description=escape(meta["description"]),
        url=SITE + path,
        robots='<meta name="robots" content="noindex">' if meta.get("noindex") == "true" else "",
        canonical="" if meta.get("noindex") == "true" else f'<link rel="canonical" href="{SITE}{path}">',
        nav=nav_links(path),
        og_image=SITE + "/assets/brand/og-image.png",
        departures=departure_board(),
    )
    # Shared blocks in src/partials/<name>.html are available as {{partial_<name>}}.
    for part in sorted((SRC / "partials").glob("*.html")):
        values["partial_" + part.stem] = fill(part.read_text(), values)
    values["body"] = fill(body, values)
    return fill(layout, values)


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC / "static", DIST)
    layout = (SRC / "layout.html").read_text()

    urls = []
    for page in sorted((SRC / "pages").glob("*.html")):
        meta, body = read_page(page)
        html = render(layout, meta, body)
        if "—" in html:
            raise SystemExit(f"{page}: em dash in output (house style: none)")
        path = meta["path"]
        if path == "/404/":
            out = DIST / "404.html"
        elif path == "/":
            out = DIST / "index.html"
        else:
            out = DIST / path.strip("/") / "index.html"
        if meta.get("noindex") != "true":
            urls.append(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html)

    order = ["/"] + [u for _, u in NAV] + ["/privacy/"]
    urls.sort(key=lambda u: order.index(u) if u in order else len(order))
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{SITE}{u}</loc></url>" for u in urls]
    sitemap.append("</urlset>\n")
    (DIST / "sitemap.xml").write_text("\n".join(sitemap))
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(urls)} pages plus 404 into dist/")


if __name__ == "__main__":
    main()
