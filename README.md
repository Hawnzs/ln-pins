# LN Pins

Phone web app for Damian's brother: an inventory of his Leen Customs car pins plus his own custom pins. It is built the same way as Ana's Book (`C:\Users\damia\Projects\AnaNails`): a static web app on GitHub Pages that he adds to his iPhone Home Screen from Safari. There is no server and no account, and his data stays on his phone.

- Live: https://hawnzs.github.io/ln-pins/
- Repo: `Hawnzs/ln-pins` (GitHub Pages from `main`, root). It was first published as `pin-garage` (v1, car meet); renamed 2026-12-13, before he installed it.
- Plan and decisions: `PLAN.md`. Safety rules: `CLAUDE.md`.

## Files

- `index.html`: the whole app. Tabs: Inventory, Add, More. One sheet to view or edit a pin.
- `getnuts-s15.webp`: the GetNuts Lab S15 widget at the top of Inventory. It is a cut-out of Leen's "Nissan - S15 Forrest Wang" pin photo.
- `catalog.json`: snapshot of Leen's pins (1,722) from `leencustoms.com/products.json`, built by `tools/build_catalog.py`. It only loads when he opens Add.
- `sw.js`: offline cache. Bump `VERSION` when app files change. It also keeps Leen photos (`ln-pins-img`) for offline use.
- `manifest.webmanifest`, `icon-*.png` (made by `tools/make_icons.py`).
- `check.py`: safety check. It runs as the pre-push hook (`.githooks/pre-push`). After a fresh clone, run `git config core.hooksPath .githooks`.
- `tools/`: `build_catalog.py`, `make_icons.py`, research scripts.
- `research/` (not in git): Leen research, including `leen-brief.md`.

## How it works

- **Inventory:**
  - The widget shows total pins, how many are different, dupes and custom pins.
  - Search covers name, maker, year, type, edition, number, notes and region.
  - Chips: All, Leen, Custom, Dupes, and one chip for each type he uses (Artist Proof, Chase, his own types).
  - Sort by recently added, name, year or most copies. Grid or list view. Tiles load 60 at a time as he scrolls.
- **Add:**
  - Search the Leen catalog and tap a pin to add it, with Undo. Tapping a pin he already has opens it instead.
  - "Add all shown" adds everything in the current results.
  - Sets and bundles are hidden unless he turns them on.
  - "+ Custom pin" adds a pin with a name and an optional photo.
- **Pin sheet (Leen and custom pins):**
  - Photo: Leen's photo, or his own, which replaces it.
  - Fields: name, type (Regular, Artist Proof, Chase, Variant, Sample, Error, or "+ Custom type…", which is saved for next time), copies (2 or more shows a DUPE tag), edition, run size, number, year, maker, notes.
  - Delete with Undo.
- **More:** backup (share sheet) and restore, check new drops, full catalog refresh, storage status.

## Data

- localStorage `ln-pins-v1` holds `{v, seq, pins: [...], settings: {view, sort, types}}`.
  - Each pin: `{id, lid (Leen product id or null), h, img, name, type, ed, run, num, q, maker, year, region, notes, photo, added}`.
  - About 350 bytes per pin, so 1,700 pins come to about 580 KB.
- IndexedDB `ln-pins`:
  - `blobs`: `photo-<id>`, his own photos (900px JPEG).
  - `meta`: `catalog` (after a refresh), `daily-YYYY-MM-DD` (7 kept), `before-restore-*`, `before-vN`.

## Update

1. Edit the files and bump `VERSION` in `sw.js`.
2. `git commit`, then `git push`.

For a new catalog snapshot, run `python tools/build_catalog.py <folder of products-N.json>`, then bump `VERSION`.

## Test locally

Run `python -m http.server 8767` in this folder. Open http://127.0.0.1:8767/ in Chrome with iPhone emulation.

## Debugging log

- 2026-12-13 (v1): Leen bundle and set products have lifestyle photos, not white backgrounds.
  - Fix: sets and bundles are hidden in Add by default.
  - Found in Chrome iPhone emulation.
- 2026-12-13 (v1): with all 1,722 pins saved, the 7 daily copies in localStorage would have gone past the ~5 MB limit, which is shared with Ana's Book.
  - Fix: daily and before-restore copies moved to IndexedDB.
  - Found by a load test.
- 2026-12-13 (v2): the "Copies" field was a `<label>` wrapping the −/+ buttons, so tapping the word "Copies" pressed −.
  - Fix: the field is now a `<div>`.
  - Found in code review before testing.
- 2026-12-13 (v2.2): the DUPE tag showed on every pin in the pin sheet, even at 1 copy. Cause: `.tag{display:inline-block}` overrides the `hidden` attribute. Fix: `[hidden]{display:none!important}`. Also Undo after Add or Add-all now redraws Inventory too. Found by Damian; cause confirmed by Flash review.
- 2026-12-13 (v2.1): the app talked about the owner in third person ("His number", "Where he got it", "His pins live only on this phone"), but the brother is the one using it.
  - Fix: neutral labels ("Number", "Notes") and "your photos".
  - Found by Damian.
- 2026-12-13 (v2): Leen photos have wide white margins, so the cars looked tiny in tiles.
  - Fix: Leen photos zoom 1.14x in tiles and 1.7x in the sheet (class `lp`). His own photos are not zoomed.
  - Found in a screenshot.
