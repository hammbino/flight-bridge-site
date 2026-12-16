# FlightBridge website: notes for Claude

This repo is public. Keep only site files here. Project notes, decisions, launch state and the DNS inventory live in the private Flight-Bridge repo under `docs/website/` (local `~/Sandbox/Flight-Bridge/docs/website/`). Read its `CURRENT_STATE.md` first and update it there, never here.

## Rules

- **Logo:** only `originals/logo.png` and its scaled copies. Never crop, redraw, recolor or AI-generate it. It has white lettering, so it always sits on navy.
- **Claims:** only what the company presentation or the Flight-Bridge repo docs support. Email automation is operating today. The booking engine and agency CRM are in development; never imply they are available.
- **Never publish:** fundraising or use of funds, ownership split, revenue projections, subscriber or customer counts, open rates, software pricing, "no competitor" claims, phone numbers, private email addresses.
- **No fabrication:** no testimonials, screenshots, customer logos or statistics. Stock photos are never captioned as Traverse Tours people or clients.
- **Copy:** plain English, short sentences, no em dashes (`build.py` refuses them), sentence case, no all-caps labels.
- **Names:** "FlightBridge" (one word, capital B, matches the FB logo) for the brand. Never "Flight-Bridge" or "Flight Bridge" in copy. "Flightbridge Travel LLC" for the legal entity.
- **Photos:** free Unsplash License (not Unsplash+), self-hosted, listed in `docs/IMAGE-CREDITS.md`.
- **DNS:** flight-bridge.com DNS is at GoDaddy and also carries Google Workspace mail, Kit sending and deals.flight-bridge.com. Never change DNS without Jeffrey's go-ahead for that specific change.
- Run `npm test` and look at screenshots before saying something works.
- **Departure board** (home page): `src/data/departures.json`. Only deals Kit confirms were sent, fare as sent, newest first. Never add a fare marked "to confirm" or a VIP package price. After adding a row with a new airport, check its label on the map (`label_anchor`, `label_dx`, `label_dy`). The map base comes from `scripts/make_route_map.py`.
