"""Build catalog.json (slim Leen Customs pin catalog) for Pin Garage.

Usage:
  python tools/build_catalog.py            # fetch live from leencustoms.com
  python tools/build_catalog.py DIR        # use products-*.json files already in DIR
Writes catalog.json next to index.html.
"""
import glob, html, json, os, re, sys, time, urllib.request
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}
NOISE = {"in stock", "new arrivals", "archive", "bfcm - licensed", "goods", "staffpicks", "best sellers",
         "sold out oe", "limit1", "lim", "display", "accessories", "limitededition", "open edition",
         "officially licensed", "jdm", "euro", "usdm", "collabs"}
MAKERS = [("Nissan", r"nissan|datsun|skyline|gt-?r|hako|s15|s14|s13|silvia|240z|350z|370z|400z|510"),
          ("Toyota", r"toyota|supra|ae86|corolla|celica|mr2|land cruiser|4runner|tacoma|gr86|chaser"),
          ("Honda", r"honda|civic|integra|s2000|nsx|acura|crx|eg6|ek9"), ("Mazda", r"mazda|rx-?7|rx-?8|miata|mx-?5"),
          ("Subaru", r"subaru|wrx|impreza|gc8|brz|brataroo"), ("Mitsubishi", r"mitsubishi|evo|lancer"),
          ("Porsche", r"porsche|911|964|993|930|carrera|gt3|singer"), ("BMW", r"bmw|e30|e36|e46|e92|m3|m4|2002"),
          ("Volkswagen", r"volkswagen|vw|golf|gti|beetle|bus|mk\d"), ("Ford", r"ford|mustang|bronco|f-?150|shelby|gt40|raptor"),
          ("Chevrolet", r"chevy|chevrolet|camaro|corvette|c-?10|impala|silverado|c/k"), ("Lamborghini", r"lamborghini|countach|miura"),
          ("Ferrari", r"ferrari|f40|f50"), ("Mercedes", r"mercedes|amg|g-?wagon|190e"), ("Audi", r"audi|quattro"),
          ("Lexus", r"lexus|is300|lfa"), ("Dodge", r"dodge|viper|charger|challenger")]

class T(HTMLParser):
    def __init__(s): super().__init__(); s.o = []
    def handle_starttag(s, t, a):
        if t in ("p", "br", "div", "li"): s.o.append(" | ")
    def handle_data(s, d): s.o.append(d)
def text(h):
    p = T(); p.feed(h or ""); return re.sub(r"\s+", " ", "".join(p.o).replace("\xa0", " ")).strip()

def fetch_all():
    out, page = [], 1
    while True:
        u = f"https://leencustoms.com/products.json?limit=250&page={page}"
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        if not d.get("products"): return out
        out += d["products"]; page += 1; time.sleep(1)

def slim(p):
    body = text(p.get("body_html"))
    tags = p.get("tags") or []
    low = [t.lower() for t in tags]
    region = next((r for r in ("JDM", "EURO", "USDM") if r.lower() in low), "")
    size = re.search(r"Size\s*:?\s*([\d.]+\s*\"?\s*x\s*[\d.]+\s*\"?)", body, re.I)
    le = re.search(r"Limited Edition(?:\s*of)?\s*(?:XXX/|XX/|X/)?\s*(\d{2,5})", body, re.I)
    if le: ed = "Limited " + le.group(1)
    elif "limitededition" in low or re.search(r"limited edition", body, re.I): ed = "Limited"
    elif "open edition" in low or re.search(r"open edition", body, re.I): ed = "Open"
    else: ed = ""
    enamel = "Hard" if re.search(r"hard enamel", body, re.I) else ("Soft" if re.search(r"soft enamel", body, re.I) else "")
    metal = re.search(r"Metal(?: Finish)?\s*:\s*([A-Za-z ]{3,30}?)(?:\s*\||$)", body)
    vendor = (p.get("vendor") or "").strip()
    hay = (p["title"] + " " + " ".join(tags)).lower()
    maker = vendor.title() if vendor and vendor.lower() != "leen customs" else next((m for m, rx in MAKERS if re.search(rx, hay)), "Other")
    if maker.upper() in ("VOLKSWAGEN", "VW"): maker = "Volkswagen"
    if maker.lower() in ("bmw",): maker = "BMW"
    if not region:
        region = {"Nissan": "JDM", "Toyota": "JDM", "Honda": "JDM", "Mazda": "JDM", "Subaru": "JDM", "Mitsubishi": "JDM",
                  "Lexus": "JDM", "Acura": "JDM", "Porsche": "EURO", "BMW": "EURO", "Volkswagen": "EURO", "Ferrari": "EURO",
                  "Mercedes": "EURO", "Audi": "EURO", "Lamborghini": "EURO", "Ford": "USDM", "Chevrolet": "USDM",
                  "Dodge": "USDM", "Shelby": "USDM"}.get(maker, "Other")
    fin = metal.group(1).strip() if metal else ""
    if fin.lower().startswith("black dye"): fin = "Black dye"
    elif fin.lower().startswith("black nickel"): fin = "Black nickel"
    imgs = [i.get("src", "") for i in (p.get("images") or [])][:4]
    img = imgs[0] if imgs else ""
    pfx = "https://cdn.shopify.com/s/files/"
    more = [u[len(pfx):] if u.startswith(pfx) else u for u in imgs[1:]]
    vs = p.get("variants") or []
    return {"i": p["id"], "h": p["handle"], "t": p["title"].strip(), "r": region, "m": maker,
            "c": [t for t in tags if t.lower() not in NOISE], "d": (p.get("published_at") or p.get("created_at") or "")[:10],
            "p": min((float(v["price"]) for v in vs if v.get("price")), default=0), "a": any(v.get("available") for v in vs),
            "img": img, "s": size.group(1).replace(" ", "") if size else "", "e": ed, "n": enamel,
            "f": fin, **({"x": more} if more else {}),
            **({"b": 1} if re.search(r"bundle|\bset\b|blind bag|mystery|starter kit|\bpack\b", p["title"], re.I) else {})}

src = sys.argv[1] if len(sys.argv) > 1 else None
if src:
    prods = []
    for f in sorted(glob.glob(os.path.join(src, "products-*.json")), key=lambda x: int(re.findall(r"(\d+)\.json", x)[0])):
        prods += json.load(open(f, encoding="utf-8"))["products"]
else:
    prods = fetch_all()
pins = [slim(p) for p in prods if (p.get("product_type") or "").lower() == "pin" and p.get("images")]
out = {"built": time.strftime("%Y-%m-%d"), "count": len(pins), "pins": pins}
with open(os.path.join(ROOT, "catalog.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print(len(pins), "pins,", os.path.getsize(os.path.join(ROOT, "catalog.json")) // 1024, "KB")
