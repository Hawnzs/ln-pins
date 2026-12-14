# LN Pins: plan (2026-12-13)

## Current direction (v2, decided 2026-12-13)

Damian dropped the car meet and Leen-dex. The app is now a plain inventory with search. It should stay small: no bloat.

- Name: **LN Pins**. Address `hawnzs.github.io/ln-pins/`. Renamed before he installed it.
- Tabs: Inventory (search, chips, sort, grid/list), Add (Leen catalog plus custom pin), More (backup, catalog).
- Pin fields: name, optional photo, type (Regular, Artist Proof, Chase, Variant, Sample, Error, or his own custom types), copies, edition, run size, his number, year, maker, notes.
- Dupe: a pin he has 2 or more copies of. It gets a DUPE tag and a ×N badge, there is a Dupes chip, and the widget shows a count.
- Widget at the top: the GetNuts Lab S15 (Forrest Wang) pin, on a pink and green card with his totals.
- Speed: the Leen catalog loads only when he opens Add, photos lazy-load, there are no cut-outs on the phone, and the catalog file is slimmed (395 KB).

Everything below is the original v1 plan (car meet). It is kept for history.

---

Original planning with Damian, step by step. Research: `research/leen-brief.md`.

## Who and why

- For Damian's brother. He collects Leen Customs pins: cartoon side-profile car pins (JDM, EURO, USDM).
- He needs a cool place to arrange and show off the pins he already has.
- No bookings. Built like Ana's Book: a web app on his Home Screen, no server, no account, data on his phone.

## Key find

Leen's store catalog is public and open to web apps (`products.json`, CORS `*`, images too). Product photos are clean side profiles on pure white. So:

- He picks the pins he owns from the real catalog and taps "Got it". No photographing needed.
- The app cuts each car out of its white background, so pins can sit on boards, shelves and scenes.
- Pins not in the store (before 2020, other brands, trades) get added with his own photo.

## Draft features

1. **Garage (his collection).** Filter by JDM / EURO / USDM, maker, collab, event, year, limited or open edition. Each pin: official photo, name, edition size, his number (like 87/250), variant or chase, size, date he got it, price paid, where from, card or case kept, duplicates, notes.
2. **Add pins.** Search the Leen catalog by name, car or tag, then tap "Got it". Or add a custom pin with a photo.
3. **Display modes (the cool part).**
   - Case wall: shelves of clear cases on stands, filled and sorted automatically. Looks like a diecast display wall. Leen sells real cases like this.
   - Pin board: drag, turn and resize pins on a surface (garage pegboard, cork, felt banner, carbon fiber). Several boards. Real-size mode to plan his physical board (pin sizes come from the catalog).
   - Car meet: pins parked along a street scene.
4. **Leen-dex.** Percent owned per collection (for example Formula Drift 9/26). Wishlist and grails. "In stock now" tag from the live catalog.
5. **Extras.** Share a board as an image (Instagram, TikTok). Shine effect that moves when he tilts the phone. Works offline. Backup and restore.

## Tech (same pattern as Ana's Book)

- Static app: `index.html`, `sw.js`, `manifest.webmanifest`, icons. GitHub Pages, repo `Hawnzs/<final-name>`.
- Storage: IndexedDB, because photos are too big for localStorage. Ask the browser for persistent storage.
- Catalog: a small snapshot ships with the app. "Check for new drops" reads page 1 of `products.json` (newest first). Cutouts are made on the phone (canvas, fill from the white edges) and cached.
- Backup: one file with data and photos, sent through the share sheet. Rolling automatic copies on the phone.

## Safety rules (lessons from Ana's Book)

- Pick the final name and address BEFORE he installs. The address holds his data. A new address = an empty garage.
- Same origin as Ana's Book (`hawnzs.github.io`). So: unique IndexedDB and key names, a cache prefix of its own, never clear shared storage.
- Ana's `sw.js` deletes every cache on that origin except its own. This only matters if both apps run on one phone, and it never touches data, only the offline copy.
- Data changes only through migrations (`DATA_VERSION` + `MIGRATIONS`), plus a `check.py` pre-push hook, as in Ana's Book.

## Risks and limits

- Leen can change or close the catalog feed at any time. The app keeps its cached copy, and each owned pin stores its own photo and data, so his collection never breaks.
- The photos and art belong to Leen. Fine for a personal fan app. Do not sell it or use their logo without permission.
- Sets: some products are sets of several pins. v1 counts the product; splitting sets comes later.
- "Pin Garage" echoes Leen's own slogan ("The Original Pin Garage"). Fine for a personal app.

## Decisions (Damian, 2026-12-13)

- iPhone.
- v1 display: car meet. Case wall and pin board are out of v1.
- He has probably thousands of pins, 99% Leen. The app is for his Leen pins only.
- Look: Tokyo night + dark garage mix (neon pink/cyan, sodium-orange light, wet asphalt reflections, kanji neon signs).

## What "thousands" changes

- The store feed has 1,722 pins (2020 on). Thousands owned means duplicates, sets, and pre-2020 pins that are not in the feed.
- Adding pins must be fast: a grid of the whole catalog with multi-select, "I own this whole collection", and a copies counter. Tapping one by one is too slow.
- The meet must stay smooth with thousands of cars: lanes scroll sideways, only visible cars are drawn, images load lazily.
- Pre-2020 and missing pins: custom add with his own photo (iPhone "lift subject" can give a cut-out picture).
- Storage: cut-outs cached on the phone at a small size. Safari cannot save WebP from a canvas, so PNG/JPEG only. Decide size limits at build time.

## Mock-up (2026-12-13)

- Canvas: https://claude.ai/artifact/Sv9Yo45R4bJUKLjtN39Vy3 (private). Two phone screens: the meet (3 lanes: EURO back, USDM middle, JDM front with 13 cars), and a car's detail sheet (real RX7 FD listing data).
- 18 real pins, cut out from Leen's white product photos with Pillow (flood fill from the edges, then a second pass removes the grey shadow under the wheels). Scripts: `tools/cutouts.py` (first pass; the shadow pass is not in it yet), `tools/leen_parse.py` (catalog to TSV and stats).

## Still open

1. Name: "Pin Garage" (working title), his name, or something else? Must be final before he installs.
2. How lanes are grouped by default: region (JDM/EURO/USDM), maker, or event/collab?

## Next steps

1. Damian reviews the mock-up and answers "Still open".
2. Build v1 (meet, detail, fast add, backup), test in Chrome iPhone emulation and on a real iPhone.
3. He installs it from the final address.
