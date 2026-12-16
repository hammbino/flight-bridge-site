"""Make web-sized copies of the brand logo and photos.

Run by hand when an original changes (needs Pillow, not used by the site build):

    python3 -m venv .venv && .venv/bin/pip install pillow
    .venv/bin/python scripts/make_assets.py

Rules (see docs/ai/DECISIONS.md):
- The logo is only ever scaled. Same proportions, same transparent padding,
  no crop, no recolor. Favicons place the untouched logo on a navy square.
- Photos are resized and re-encoded only.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ORIG = ROOT / "originals"
OUT = ROOT / "src" / "static" / "assets"
NAVY = (11, 19, 32)  # #0B1320, sampled from the presentation background

PHOTOS = {
    # name: (source file, widths)
    "airport-gate": ("photos/airport-gate.jpg", (800, 1600)),
    "route-planning": ("photos/route-planning.jpg", (700, 1400)),
}


def scale_rgba(img, size):
    # Resize in premultiplied alpha so edges don't pick up dark fringes.
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def logo_files():
    logo = Image.open(ORIG / "logo.png").convert("RGBA")
    w, h = logo.size
    brand = OUT / "brand"
    brand.mkdir(parents=True, exist_ok=True)
    for width in (130, 260, 520):
        height = round(h * width / w)
        scale_rgba(logo, (width, height)).save(brand / f"logo-{width}.png", optimize=True)

    # Square icon: the full logo, scaled to fit with a margin, centered on navy.
    def icon(size, margin=0.1):
        canvas = Image.new("RGBA", (size, size), NAVY + (255,))
        box = round(size * (1 - 2 * margin))
        lw, lh = box, round(h * box / w)
        small = scale_rgba(logo, (lw, lh))
        canvas.alpha_composite(small, ((size - lw) // 2, (size - lh) // 2))
        return canvas

    icon(180).convert("RGB").save(OUT.parent / "apple-touch-icon.png", optimize=True)
    icon(192).save(brand / "icon-192.png", optimize=True)
    icon(512).save(brand / "icon-512.png", optimize=True)
    icon(32, margin=0.04).save(brand / "favicon-32.png", optimize=True)
    icon(64, margin=0.04).save(
        OUT.parent / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)]
    )


def photo_files():
    out = OUT / "photos"
    out.mkdir(parents=True, exist_ok=True)
    for name, (src, widths) in PHOTOS.items():
        img = Image.open(ORIG / src).convert("RGB")
        for width in widths:
            height = round(img.height * width / img.width)
            small = img.resize((width, height), Image.LANCZOS)
            small.save(out / f"{name}-{width}.jpg", quality=80, optimize=True, progressive=True)
            small.save(out / f"{name}-{width}.webp", quality=78, method=6)


if __name__ == "__main__":
    logo_files()
    photo_files()
    for f in sorted(OUT.rglob("*")) + [OUT.parent / "favicon.ico", OUT.parent / "apple-touch-icon.png"]:
        if f.is_file():
            print(f"{f.relative_to(ROOT)}  {f.stat().st_size // 1024} KB")
