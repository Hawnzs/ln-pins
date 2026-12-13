# Pin Garage

Phone web app for Damian's brother: his Leen Customs car pins parked at a Tokyo night car meet. Built like Ana's Book (`C:\Users\damia\Projects\AnaNails`): static web app on GitHub Pages, added to the iPhone Home Screen from Safari. No server, no account. His data stays on his phone.

- Live: https://hawnzs.github.io/pin-garage/
- Repo: `Hawnzs/pin-garage` (GitHub Pages from `main`, root)
- Mock-up: https://claude.ai/artifact/Sv9Yo45R4bJUKLjtN39Vy3
- Plan and decisions: `PLAN.md`. Safety rules: `CLAUDE.md`.

## Files

- `index.html`: the whole app. Tabs: Meet, Garage, Leen-dex, More; pin details sheet; custom pin sheet.
- `catalog.json`: snapshot of Leen's pins (1,722) from `leencustoms.com/products.json`. Built by `tools/build_catalog.py`.
- `sw.js`: offline cache. Bump `VERSION` when app files change. Also keeps Leen photos (`pin-garage-img`) for offline use.
- `manifest.webmanifest`, `icon-*.png` (`tools/make_icons.py`).
- `check.py`: safety check, runs as the pre-push hook (`.githooks/pre-push`; after a fresh clone: `git config core.hooksPath .githooks`).
- `tools/`: `build_catalog.py` (catalog), `make_icons.py`, `cutouts.py` + `leen_parse.py` (research scripts).
- `research/` (not in git): Leen research, `leen-brief.md`.

## How it works

- **Meet:** owned pins park in lanes by Region, Maker, Year or "My lanes" (his own lanes, set per pin). Lanes scroll sideways and only draw the cars on screen, so thousands are fine.
- **Cut-outs:** made on the phone from Leen's white product photos (flood fill from the edges, then a pass that removes the grey shadow under the wheels). If the first photo is not on white, it tries the product's other photos; if none works, the photo shows as a framed picture.
- **Garage:** the whole Leen catalog. Tap a pin = he owns it (Undo in the toast). "Own all shown" for bulk, search, Owned/Missing, region chips. Sets, bundles and mystery bags are hidden unless "Sets & bundles" is on. "+" adds a pin that is not in the catalog, with his own photo (shot on white paper it gets cut out too).
- **Leen-dex:** percent owned overall and per region, maker, series/collab, year (single pins only). Tap a row to see those pins in Garage.
- **More:** backup (share sheet: Files/iCloud/AirDrop) and restore, check new drops (page 1 of the live feed), full catalog refresh, own lanes, storage status.

## Data

- localStorage `pin-garage-v1`: `{v, owned: {productId: {q, at, lane, note, snap}}, custom: [...], settings: {group, lanes}}`. About 260 bytes per owned pin.
- IndexedDB `pin-garage`: `blobs` (`photo-<id>` his own photos), `meta` (`catalog` after a refresh, `daily-YYYY-MM-DD` x7, `before-restore-*`, `before-vN`).

## Update

Edit files, bump `VERSION` in `sw.js`, `git commit`, `git push`. New catalog snapshot: `python tools/build_catalog.py`, then bump `VERSION`. The phone picks up the new version next time the app opens with internet.

## Test locally

`python -m http.server 8766` in this folder, open http://127.0.0.1:8766/ in Chrome with iPhone emulation.

## Debugging log

- 2026-12-13: Leen bundle/set products have lifestyle photos (boxes on tinsel), not white backgrounds, so they showed as rectangles in the lanes. Fix: try the product's other photos for a white one; otherwise show it framed; sets/bundles hidden in Garage by default. Found in Chrome iPhone emulation.
- 2026-12-13: With all 1,722 pins owned, saved data was 565 KB and the 7 daily copies in localStorage would pass the ~5 MB limit (shared with Ana's Book). Fix: daily and before-restore copies moved to IndexedDB, per-pin snapshot cut to basics (443 KB). Found by a load test.
