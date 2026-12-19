"""Extract the original falcon/A logo onto transparency and export web sizes.

env -u PYTHONPATH python3 _brand/falcon.py
Source: _brand/source/falcon-original.jpg (owner artwork, ink on off-white paper).
Every shape in the artwork is outlined in black, so: deep ink keeps its exact
pixels at alpha 1; the anti-aliased rim is un-mixed as black over paper, which
removes the light halo a plain colour key leaves on dark backgrounds.
"""
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

HERE = Path(__file__).parent
OUT = HERE.parent / "assets/brand"
src = np.asarray(Image.open(HERE / "source/falcon-original.jpg").convert("RGB")).astype(np.float32)

BG = np.array([248, 249, 243], np.float32)   # median paper colour (border sample)
INK = 13.0                                    # outline black in the artwork
NOISE = 7.0                                   # paper texture amplitude

diff = (BG - src).max(-1)                     # how far any channel sits below paper
ink = Image.fromarray(((diff > 50) * 255).astype(np.uint8))
core = np.asarray(ink.filter(ImageFilter.MinFilter(7))) > 0   # ink eroded by 3px

lum = src.mean(-1)
rim_a = np.clip((BG.mean() - lum - NOISE) / (BG.mean() - INK - NOISE), 0, 1)
alpha = np.where(core, 1.0, rim_a)
rgb = np.where(core[..., None], src, INK)
alpha[alpha < .04] = 0

rgba = np.dstack([rgb, alpha * 255]).round().astype(np.uint8)
img = Image.fromarray(rgba, "RGBA")
img = img.crop(img.getbbox())
# The artwork is a symmetric mark; centre it in a box with even padding.
w, h = img.size
pad = round(w * .02)
canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
canvas.paste(img, (pad, pad))
canvas.save(OUT / "falcon-master.png", optimize=True)

for width in (640, 1120):
    r = canvas.resize((width, round(canvas.height * width / canvas.width)), Image.LANCZOS)
    r.save(OUT / f"falcon-{width}.webp", quality=86, method=6)
    r.save(OUT / f"falcon-{width}.avif", quality=70)
    if width == 640:
        r.save(OUT / "falcon-640.png", optimize=True)   # fallback for engines without webp/avif

# self-check: paper is gone, artwork is intact
a = np.asarray(canvas)[..., 3]
assert a[0].max() == 0 and a[-1].max() == 0 and a[:, 0].max() == 0 and a[:, -1].max() == 0
assert (a == 255).mean() > .25, "artwork lost opacity"
print(canvas.size, f"opaque {(a == 255).mean():.2%}")
