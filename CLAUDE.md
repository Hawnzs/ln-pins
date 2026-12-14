# LN Pins: rules for every change

Phone web app for Damian's brother: inventory of his Leen Customs car pins plus his own custom pins. His inventory exists ONLY on his iPhone. Breaking these rules can wipe it, or touch Ana's Book.

## Same address as Ana's Book

Both apps live on `https://hawnzs.github.io`, so they share browser storage on any phone that has both. Everything this app stores is named `ln-pins*`. Never touch anything else. Read `C:\Users\damia\Projects\AnaNails\CLAUDE.md` before changing anything there.

## Never

- Never rename the GitHub repo `Hawnzs/ln-pins`, change its owner, turn off GitHub Pages, or move the app. The address IS his data: a new address = an empty inventory.
- Never change `var KEY = 'ln-pins-v1';` or `var IDB_NAME = 'ln-pins';` in `index.html`.
- Never add `localStorage.clear()`, `removeItem(`, `indexedDB.deleteDatabase(`, or anything that deletes or replaces saved data without him confirming.
- Never delete caches except `ln-pins-app-*` in `sw.js`.
- Never change `start_url` / `scope` / `id` in `manifest.webmanifest`.
- Never remove or rename a saved field (`pins`, `settings`, `seq`, and the fields of each pin). Only add.
- Never use `--no-verify` to skip the safety check.

## Always

- Data format change: bump `DATA_VERSION` and add `MIGRATIONS[n]` in `index.html`. `load()` keeps a copy of the old data (IndexedDB `before-vN`) before migrating.
- App files changed (`index.html`, `catalog.json`, manifest, icons): bump `VERSION` in `sw.js`.
- Before pushing: `python check.py` (also the git pre-push hook; after a fresh clone run `git config core.hooksPath .githooks`).
- Test with existing data: load the old version, add pins, load the new version, confirm they are all still there.
- Log fixes in README "## Debugging log".

## Built-in safety nets (keep them)

- Unreadable saved data is parked under `ln-pins-v1-unreadable-*`, never overwritten.
- Rolling daily copies, last 7 days: IndexedDB `ln-pins` › `meta` › `daily-YYYY-MM-DD`.
- Copy before restore: IndexedDB `before-restore-*`.
- Each pin stores its own name, photo link and details, so it survives Leen removing the product.
- Manual backup/restore in the More tab (includes his own photos).
