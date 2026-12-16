# Image and font sources

Every image and font on the site, where it came from, and the license. Update this file whenever an asset is added or replaced.

## Brand

| File | Source | Notes |
|---|---|---|
| `originals/logo.png` | FlightBridge approved logo. Came in `flight-bridge-site.zip`, extracted from the company presentation (`Flightbridge Travel LLC_USA.pdf`, PDF image object 12 plus its transparency mask). | Verified 2026-12-15: every visible pixel and the full alpha channel match the logo inside the presentation exactly. 1664 x 1280, RGBA. |
| `src/static/assets/brand/logo-*.png` | Scaled copies of `originals/logo.png` (`scripts/make_assets.py`). | Scale only. Proportions (1.3:1) and transparent padding kept. |
| `favicon.ico`, `apple-touch-icon.png`, `assets/brand/icon-*.png`, `favicon-32.png` | Untouched logo, scaled and centered on a navy (#0B1320) square. | The logo itself is not cropped, redrawn or recolored. |
| `assets/brand/og-image.png` | Rendered from `scripts/og-image.html` (`node scripts/og-image.js`). | Original logo plus the wordmark and tagline in the presentation fonts, matching slide 1. |

## Photos

All from Unsplash under the [Unsplash License](https://unsplash.com/license): free for commercial use, no permission or attribution required (we credit anyway). Each was checked on its photo page on 2026-12-15 as "Free to use under the Unsplash License", not Unsplash+.

| Used as | File | Photo page | Photographer |
|---|---|---|---|
| Home page hero | `assets/photos/airport-gate-*` | https://unsplash.com/photos/airplane-at-airport-gate-viewed-through-window-GsVO12cQrzA | D YQ (@18180604860d) |
| For agencies page | `assets/photos/route-planning-*` | https://unsplash.com/photos/person-writing-on-white-paper-ZWD3Dx6aUJg | Glenn Carstens-Peters |
| Spare, not on the site | `originals/photos/jet-tarmac.jpg` | https://unsplash.com/photos/a-large-jetliner-sitting-on-top-of-an-airport-tarmac-30vCE6l4URo | Dawid Tkocz |

The photos are generic travel scenes. The site never presents them as Traverse Tours, its agents, or its clients.

The two photos in the original zip (`agent.jpg`, `travel.jpg`) were the AI-generated images from the presentation. They were removed.

## Fonts

| Font | File | License |
|---|---|---|
| Montserrat (variable, latin subset) | `src/static/fonts/montserrat-latin-var.woff2` | SIL Open Font License 1.1. Downloaded from Google Fonts 2026-12-15, self-hosted. |
| Inter (variable, latin subset) | `src/static/fonts/inter-latin-var.woff2` | SIL Open Font License 1.1. Downloaded from Google Fonts 2026-12-15, self-hosted. |

Both are the fonts used in the company presentation.

## Map

| File | Source | License |
|---|---|---|
| `src/data/basemap.json` (home page route map) | Natural Earth 1:50m admin 0 countries and admin 1 boundary lines (https://www.naturalearthdata.com), simplified by `scripts/make_route_map.py` | Public domain. No attribution required. |
