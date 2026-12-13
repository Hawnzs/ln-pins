"""Draw the Pin Garage Home Screen icons (neon car on a night lot)."""
import os
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 1024
def draw():
    im = Image.new("RGBA", (S, S), (9, 8, 15, 255))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse((120, 160, 900, 760), fill=(255, 61, 139, 90)); glow = glow.filter(ImageFilter.GaussianBlur(120)); im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 700, S, S), fill=(18, 17, 25, 255))
    for x in range(40, S, 250): d.polygon([(x, 700), (x + 12, 700), (x - 40, S), (x - 52, S)], fill=(255, 255, 255, 40))
    d.rectangle((0, 696, S, 704), fill=(255, 179, 71, 255))
    neon = Image.new("RGBA", (S, S), (0, 0, 0, 0)); n = ImageDraw.Draw(neon)
    body = [(150, 640), (170, 560), (260, 520), (380, 420), (600, 410), (720, 500), (860, 530), (885, 600), (880, 640)]
    n.line(body + [body[0]], fill=(53, 224, 255, 255), width=34, joint="curve")
    n.line([(410, 440), (590, 432), (680, 505), (330, 515)], fill=(53, 224, 255, 255), width=22, joint="curve")
    for cx in (300, 730):
        n.ellipse((cx - 85, 560, cx + 85, 730), outline=(255, 61, 139, 255), width=34)
    blur = neon.filter(ImageFilter.GaussianBlur(26)); im.alpha_composite(blur); im.alpha_composite(blur); im.alpha_composite(neon)
    refl = neon.transpose(Image.FLIP_TOP_BOTTOM).crop((0, S - 760, S, S - 760 + 300))
    a = refl.getchannel("A").point(lambda v: v * 0.25); refl.putalpha(a)
    im.alpha_composite(refl.filter(ImageFilter.GaussianBlur(6)), (0, 730))
    return im.convert("RGB")
img = draw()
for size in (180, 192, 512):
    img.resize((size, size), Image.LANCZOS).save(os.path.join(ROOT, f"icon-{size}.png"), optimize=True)
print("icons written")
