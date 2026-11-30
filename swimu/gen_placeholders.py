# Generates labeled placeholder PNGs at the exact sizes the design
# expects. Hanjo generates the real assets separately; each real image
# replaces the file of the same name in assets/img/ (same size), and a
# rebuild carries it through. Run: python gen_placeholders.py

from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

IVORY = (246, 239, 227, 255)
ESPRESSO = (42, 33, 28, 255)
ROSE = (180, 72, 90, 255)

# name -> (width, height, transparent_background)
ASSETS = {
    # identity
    "logo-mark":                    (128, 128, True),
    # hero objects
    "free-prompts-book":            (700, 700, True),
    "book-plinth":                  (900, 440, True),
    # awards (each a complete official gold award image)
    "award-phd":                    (620, 330, True),
    "award-winning-prompts":        (620, 330, True),
    "award-monk":                   (620, 330, True),
    "plate-bg-gold":                (620, 330, True),
    # the four shop objects — tangible, physical-looking
    "product-professional-pack":     (640, 640, True),
    "product-professional-handbook": (640, 640, True),
    "product-smile-pack":            (640, 640, True),
    "product-smile-handbook":        (640, 640, True),
    # floating surreal shapes (transparent, unique texture each)
    "shape-crystal-1":              (440, 440, True),
    "shape-crystal-2":              (360, 360, True),
    "shape-digital-1":              (440, 440, True),
    "shape-digital-2":              (360, 360, True),
    "shape-spiritual-1":            (420, 420, True),
    "shape-fusion-1":               (460, 460, True),
    "shape-artistic-1":             (500, 500, True),
    "shape-artistic-2":             (380, 380, True),
    # page texture overlay (tileable grain)
    "texture-grain":                (400, 400, False),
    # button icons (line icons, transparent)
    "icon-prompt-engineering":      (48, 48, True),
    "icon-buddhism":                (48, 48, True),
    "icon-shop":                    (48, 48, True),
    "icon-smile":                   (48, 48, True),
    "icon-about":                   (48, 48, True),
    "icon-login":                   (48, 48, True),
    "icon-join":                    (48, 48, True),
    "icon-free-prompts":            (48, 48, True),
    "icon-show-everything":         (48, 48, True),
}

def make(name, w, h, transparent):
    img = Image.new("RGBA", (w, h),
                    (0, 0, 0, 0) if transparent else IVORY)
    d = ImageDraw.Draw(img)
    # a soft dashed frame and center label so every zone announces itself
    step = 12
    for x in range(0, w, step * 2):
        d.line([(x, 1), (min(x + step, w), 1)], fill=ROSE, width=2)
        d.line([(x, h - 2), (min(x + step, w), h - 2)], fill=ROSE, width=2)
    for y in range(0, h, step * 2):
        d.line([(1, y), (1, min(y + step, h))], fill=ROSE, width=2)
        d.line([(w - 2, y), (w - 2, min(y + step, h))], fill=ROSE, width=2)
    label = f"{name}\n{w} x {h}"
    if w >= 120:
        bbox = d.multiline_textbbox((0, 0), label, align="center")
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad = 10
        d.rounded_rectangle(
            [(w - tw) / 2 - pad, (h - th) / 2 - pad,
             (w + tw) / 2 + pad, (h + th) / 2 + pad],
            radius=8, fill=(246, 239, 227, 235), outline=ROSE, width=2)
        d.multiline_text(((w - tw) / 2, (h - th) / 2), label,
                         fill=ESPRESSO, align="center")
    else:
        d.rectangle([6, 6, w - 7, h - 7], outline=ROSE, width=2)
    img.save(OUT / f"{name}.png")

def make_grain(name, w, h):
    """A real, quiet paper grain — usable at once, still replaceable."""
    import random
    random.seed(2222)
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    for _ in range(w * h // 22):
        x, y = random.randrange(w), random.randrange(h)
        shade = random.choice([(42, 33, 28), (122, 108, 96), (255, 250, 240)])
        d.point((x, y), fill=shade + (random.randrange(4, 14),))
    img.save(OUT / f"{name}.png")

for name, (w, h, tr) in ASSETS.items():
    if name == "texture-grain":
        make_grain(name, w, h)
    else:
        make(name, w, h, tr)
print(f"Wrote {len(ASSETS)} placeholders into {OUT}")
