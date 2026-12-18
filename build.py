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
import math
import re
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
SITE = "https://flight-bridge.com"
BRAND = "FlightBridge"
CONTACT_EMAIL = "owner@flight-bridge.com"  # confirmed by Jeffrey 2026-12-17 (decision W-007 in the private Flight-Bridge repo)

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
    """Split-flap characters: one card per character."""
    return '<span class="flaps">' + "".join(f'<span class="flap">{escape(c)}</span>' for c in text) + "</span>"


def load_departures():
    data = json.loads((SRC / "data" / "departures.json").read_text())
    size = data["page_size"]
    for i, r in enumerate(data["rows"]):
        r["page"] = i // size
    data["pages"] = (len(data["rows"]) + size - 1) // size
    return data


def money(n):
    return f"${n:,}"


def departure_board():
    """Home page board. Returns the screen reader table and the visual, cycling board.

    The visual board (aria-hidden) flips through pages of `page_size` deals. The table
    underneath it lists every deal once, for screen readers and for reduced motion.
    """
    data = load_departures()
    sr_rows = "".join(
        f"<tr><td>{escape(r['city'])} ({escape(r['code'])})</td><td>{escape(r['airline'])}</td><td>{money(r['fare'])}</td></tr>"
        for r in data["rows"]
    )
    table = (
        '<div class="visually-hidden"><table>'
        f"<caption>Deals FlightBridge emailed to Traverse Tours travelers, from {escape(data['from'])}. "
        "Round-trip fares as of the day each email went out.</caption>"
        '<thead><tr><th scope="col">Destination</th><th scope="col">Airline</th><th scope="col">Round trip</th></tr></thead>'
        f"<tbody>{sr_rows}</tbody></table></div>"
    )
    pages = []
    for p in range(data["pages"]):
        rows = "".join(
            f'<div class="b-row"><span class="b-city">{escape(r["city"])}</span>'
            f'<span class="b-code">{flaps(r["code"])}</span>'
            f'<span class="b-airline">{escape(r["airline"])}</span>'
            f'<span class="b-fare">{flaps(money(r["fare"]).replace(",", ""))}</span></div>'
            for r in data["rows"]
            if r["page"] == p
        )
        pages.append(f'<div class="bp bp-{p}">{rows}</div>')
    # Page picker: one radio per page plus "all pages, cycling" (checked by default).
    # Pure CSS (the site runs no scripts): the bars under the board are their labels,
    # and board.css shows the picked page while one of these is checked.
    n = data["pages"]
    picker = (
        '<div class="bp-picker">'
        '<input type="radio" name="board-page" id="board-auto" class="bp-auto" checked '
        'aria-label="Cycle through every page of deals">'
        + "".join(
            f'<input type="radio" name="board-page" id="bp-pick-{p}" class="bp-pick" '
            f'aria-label="Show deals page {p + 1} of {n}">'
            for p in range(n)
        )
        + "</div>"
    )
    visual = (
        picker
        + '<div class="board-visual" aria-hidden="true">'
        '<div class="b-row b-labels"><span class="b-city">Destination</span><span class="b-code">To</span>'
        '<span class="b-airline">Airline</span><span class="b-fare">Round trip</span></div>'
        f'<div class="board-pages">{"".join(pages)}</div>'
        + '<div class="board-dots">'
        + "".join(
            f'<label class="pip pip-{p}" for="bp-pick-{p}"><span class="pip-bar"><span class="dot dot-{p}"></span></span></label>'
            for p in range(n)
        )
        + "</div>"
        "</div>"
    )
    return table + visual


def route_map():
    """Route map: Salt Lake City to every deal. All routes faint; the current page's routes bright.

    Decorative (aria-hidden): the table carries the same information for screen readers.
    """
    data = load_departures()
    base = json.loads((SRC / "data" / "basemap.json").read_text())
    pr = base["projection"]

    def merc(lat):
        return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))

    scale = pr["width"] / math.radians(pr["east"] - pr["west"])

    def xy(lat, lon):
        return math.radians(lon - pr["west"]) * scale, (merc(pr["north"]) - merc(lat)) * scale

    ox, oy = xy(data["origin"]["lat"], data["origin"]["lon"])
    faint, live, dots, labels = [], [], [], []
    for r in data["rows"]:
        x, y = xy(r["lat"], r["lon"])
        mx, my = (ox + x) / 2, (oy + y) / 2
        dx, dy = x - ox, y - oy
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length  # perpendicular to the route
        if ny > 0:  # always bow the arc north
            nx, ny = -nx, -ny
        bend = 0.2 * length
        cx, cy = mx + nx * bend, my + ny * bend
        d = f"M{ox:.1f} {oy:.1f}Q{cx:.1f} {cy:.1f} {x:.1f} {y:.1f}"
        faint.append(f'<path d="{d}"/>')
        live.append(f'<path class="rl rl-{r["page"]}" pathLength="1" d="{d}"/>')
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5"/>')
        labels.append(
            f'<text class="lbl lbl-{r["page"]}" x="{x + r["label_dx"]:.1f}" y="{y + r["label_dy"]:.1f}" '
            f'text-anchor="{r["label_anchor"]}">{escape(r["code"])}</text>'
        )
    w, h = base["width"], base["height"]
    return (
        f'<svg class="route-map" viewBox="0 0 {w:.0f} {h:.0f}" aria-hidden="true" focusable="false">'
        f'<path class="map-land" d="{base["land"]}"/>'
        f'<path class="map-borders" d="{base["borders"]}"/>'
        f'<g class="routes-faint">{"".join(faint)}</g>'
        f'<g class="routes-live">{"".join(live)}</g>'
        f'<g class="ap-dots">{"".join(dots)}</g>'
        f'<g class="ap-labels">{"".join(labels)}</g>'
        f'<g class="origin"><circle class="origin-ring" cx="{ox:.1f}" cy="{oy:.1f}" r="10"/>'
        f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="5"/><text x="{ox - 10:.1f}" y="{oy - 10:.1f}" text-anchor="end">SLC</text></g>'
        "</svg>"
    )


def board_css():
    """Timing for the cycling board, written to dist/board.css so it always matches the data.

    Every page shares one cycle of pages x seconds. Page k (and its routes, labels and dot)
    runs the same keyframes delayed by k x seconds. Base styles keep everything hidden
    until its turn (fill mode none), so nothing shows during the delay.
    """
    data = load_departures()
    n, t = data["pages"], data["seconds_per_page"]
    cycle = n * t
    share = 100 / n
    flip = 0.6 / cycle * 100
    fade = 0.4 / cycle * 100
    draw = 1.0 / cycle * 100
    css = [
        f"/* Generated by build.py from src/data/departures.json: {n} pages, {t}s each. */",
        "@keyframes bp-show { "
        f"0% {{ opacity: 1; visibility: visible; }} {share - fade:.3f}% {{ opacity: 1; visibility: visible; }} "
        f"{share:.3f}% {{ opacity: 0; visibility: hidden; }} 100% {{ opacity: 0; visibility: hidden; }} }}",
        "@keyframes flap-cycle { "
        f"0% {{ transform: perspective(300px) rotateX(-90deg); }} {flip * 0.65:.3f}% {{ transform: perspective(300px) rotateX(12deg); }} "
        f"{flip:.3f}% {{ transform: none; }} 100% {{ transform: none; }} }}",
        "@keyframes route-live { "
        f"0% {{ stroke-dashoffset: 1; opacity: 1; }} {draw:.3f}% {{ stroke-dashoffset: 0; opacity: 1; }} "
        f"{share - fade:.3f}% {{ stroke-dashoffset: 0; opacity: 1; }} {share:.3f}% {{ stroke-dashoffset: 0; opacity: 0; }} "
        "100% { stroke-dashoffset: 0; opacity: 0; } }",
        ".bp, .rl, .lbl, .dot { animation-duration: %ss; animation-iteration-count: infinite; animation-fill-mode: none; animation-timing-function: linear; }" % cycle,
        ".bp, .lbl, .dot { animation-name: bp-show; }",
        ".rl { animation-name: route-live; animation-timing-function: ease-out; }",
        ".bp .flap { animation: flap-cycle %ss cubic-bezier(.3, .7, .3, 1) infinite none; }" % cycle,
    ]
    # A picked page (bars under the board) stops the cycle and shows just that page.
    css += [
        "@keyframes flap-once { 0% { transform: perspective(300px) rotateX(-90deg); } 65% { transform: perspective(300px) rotateX(12deg); } 100% { transform: none; } }",
        ".board:has(.bp-pick:checked) :is(.bp, .rl, .lbl, .dot, .flap) { animation: none; }",
    ]
    for k in range(n):
        picked = f".board:has(#bp-pick-{k}:checked)"
        css += [
            f"{picked} :is(.bp-{k}, .lbl-{k}, .dot-{k}) {{ opacity: 1; visibility: visible; }}",
            f"{picked} .rl-{k} {{ opacity: 1; stroke-dashoffset: 0; }}",
            f"{picked} .bp-{k} .flap {{ animation: flap-once 0.6s cubic-bezier(.3, .7, .3, 1) both; }}",
            f"{picked} .pip-{k} .pip-bar {{ background: #3d5272; }}",
        ]
    for k in range(n):
        css.append(f".bp-{k}, .rl-{k}, .lbl-{k}, .dot-{k} {{ animation-delay: {k * t}s; }}")
        for row in range(1, data["page_size"] + 1):
            for cell in range(1, 6):
                delay = k * t + (row - 1) * 0.09 + (cell - 1) * 0.04
                css.append(f".bp-{k} .b-row:nth-child({row}) .flap:nth-child({cell}) {{ animation-delay: {delay:.2f}s; }}")
    return "\n".join(css) + "\n"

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
        extra_css='<link rel="stylesheet" href="/board.css">' if meta.get("board") == "true" else "",
        canonical="" if meta.get("noindex") == "true" else f'<link rel="canonical" href="{SITE}{path}">',
        nav=nav_links(path),
        og_image=SITE + "/assets/brand/og-image.png",
        departures=departure_board(),
        route_map=route_map(),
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
    (DIST / "board.css").write_text(board_css())
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(urls)} pages plus 404 into dist/")


if __name__ == "__main__":
    main()
