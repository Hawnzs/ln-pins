"""Safety check for Pin Garage. Runs before every push (git pre-push hook).

Fails if a change could wipe his garage, touch Ana's Book data on the same
origin (hawnzs.github.io), or move the app to a new address.
Run by hand: python check.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
REPO = "Hawnzs/pin-garage"
KEY = "pin-garage-v1"
errors = []

html = (HERE / "index.html").read_text(encoding="utf-8")
sw = (HERE / "sw.js").read_text(encoding="utf-8")
manifest = (HERE / "manifest.webmanifest").read_text(encoding="utf-8")

# 1. Storage names never change
if f"var KEY = '{KEY}';" not in html:
    errors.append(f"Storage key changed. It must stay  var KEY = '{KEY}';")
if "var IDB_NAME = 'pin-garage';" not in html:
    errors.append("IndexedDB name changed. It must stay  var IDB_NAME = 'pin-garage';")

# 2. Nothing that deletes his data, or anything shared with Ana's Book
for bad in ["localStorage.clear(", "sessionStorage.clear(", "indexedDB.deleteDatabase(", "removeItem(KEY)", "ana-book"]:
    if bad in html or bad in sw:
        errors.append(f"Found '{bad}': this could delete his garage or touch Ana's Book.")
if "removeItem(" in html:
    errors.append("Found removeItem(: nothing in localStorage should ever be removed.")
for m in re.finditer(r"idbDel\(([^)]*)\)", html):
    if m.group(1).strip() != "store, k" and "'photo-'" not in m.group(1) and "dailies.shift(" not in m.group(1):
        errors.append(f"Unexpected idbDel({m.group(1)}): only a custom pin's own photo or an old daily copy may be deleted.")
if "k.indexOf('pin-garage-app-') === 0" not in sw:
    errors.append("sw.js must only delete caches named 'pin-garage-app-*' (Ana's Book shares this origin).")

# 3. Data format can only move forward, with a migration for each step
dv = re.search(r"var DATA_VERSION = (\d+);", html)
if not dv:
    errors.append("DATA_VERSION is missing.")
else:
    n = int(dv.group(1))
    for v in range(2, n + 1):
        if not re.search(rf"\n\s*{v}\s*:\s*function", html):
            errors.append(f"DATA_VERSION is {n} but there is no MIGRATIONS[{v}].")
    try:
        old = subprocess.run(["git", "show", "origin/main:index.html"], cwd=HERE, capture_output=True, text=True, encoding="utf-8").stdout
        ov = re.search(r"var DATA_VERSION = (\d+);", old or "")
        if ov and n < int(ov.group(1)):
            errors.append(f"DATA_VERSION went down ({ov.group(1)} -> {n}). Never go back.")
    except Exception:
        pass

# 4. Address and app identity stay the same
if '"start_url": "./"' not in manifest or '"scope": "./"' not in manifest:
    errors.append("manifest start_url/scope must stay './'.")
try:
    remote = subprocess.run(["git", "remote", "get-url", "origin"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    if remote and not remote.rstrip("/").removesuffix(".git").endswith(REPO):
        errors.append(f"git remote is '{remote}', must be {REPO}. A new address = an empty garage.")
except Exception as e:
    errors.append(f"Could not read git remote: {e}")

# 5. catalog.json must be valid and not shrink badly
try:
    cat = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
    if len(cat.get("pins", [])) < 1000:
        errors.append(f"catalog.json has only {len(cat.get('pins', []))} pins. Something went wrong building it.")
except Exception as e:
    errors.append(f"catalog.json is not valid JSON: {e}")

# 6. Service worker version bumped when app files change
try:
    changed = subprocess.run(["git", "diff", "--name-only", "origin/main", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.split()
    app_files = {"index.html", "catalog.json", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png"}
    if app_files & set(changed) and "sw.js" not in changed:
        errors.append("App files changed but sw.js VERSION was not bumped.")
except Exception:
    pass

if errors:
    print("SAFETY CHECK FAILED - not pushing:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("Safety check passed.")
