# Flight-Bridge website

The website for Flight-Bridge (Flightbridge Travel LLC) at https://flight-bridge.com.

Plain HTML and CSS built by a small Python script. No framework, database or tracking. Hosted on GitHub Pages.

## Work on it

```bash
npm install          # once: Playwright, for tests only
npm run serve        # build and preview at http://localhost:8765
npm test             # build, then smoke tests at phone, tablet and desktop sizes
node tests/screenshots.js   # full-page screenshots into test-results/shots (with npm run serve running)
```

- Page copy: `src/pages/*.html` (front matter: `path`, `title`, `description`).
- Shared header and footer: `src/layout.html`. Shared blocks: `src/partials/`.
- Styles: `src/static/style.css`. Images and fonts: `src/static/`.
- `python3 build.py` writes the site to `dist/` (Python standard library only, not committed).

## Deploy

Pushing to `main` runs `.github/workflows/pages.yml`: build, tests, then deploy to GitHub Pages. If the tests fail, nothing is deployed.

## Images

Originals are in `originals/`. Web copies come from `scripts/make_assets.py` (needs Pillow). The share image comes from `node scripts/og-image.js`. Sources and licenses: `docs/IMAGE-CREDITS.md`.

## After a DNS or hosting change

The launch check script lives in the private Flight-Bridge repo (`scripts/check_website_launch.py`).
