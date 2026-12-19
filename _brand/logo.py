"""Small marks and icons from the owner's vector logo set (_brand/source/Falcon-*.svg).

Header/footer: Falcon-Compact.svg. Favicons: Falcon-Micro.svg. App icons: Compact on an ink tile.
SVGs are copied as supplied; rasters are rendered from them (never downscaled from the hero PNG).
Run: env -u PYTHONPATH python3 -B _brand/logo.py  (needs playwright + /usr/bin/chromium, PIL)
"""
from pathlib import Path
import io, shutil

R = Path(__file__).resolve().parent.parent
SRC = R / '_brand/source'
INK = '#0b0d10'


def render(page, svg, px, tile=False):
    pad, bg = (round(px * .1), INK) if tile else (0, 'transparent')
    page.set_viewport_size({'width': px, 'height': px})
    page.set_content(f'<style>*{{margin:0}}html,body{{background:{bg}}}svg{{display:block;width:{px - 2 * pad}px;height:{px - 2 * pad}px;margin:{pad}px}}</style>{svg}')
    return page.screenshot(omit_background=not tile)


if __name__ == '__main__':
    from PIL import Image
    from playwright.sync_api import sync_playwright
    brand, img = R / 'assets/brand', R / 'assets/images'
    shutil.copy(SRC / 'Falcon-Compact.svg', brand / 'falcon-mark.svg')
    shutil.copy(SRC / 'Falcon-Micro.svg', brand / 'falcon-micro.svg')
    compact, micro = (SRC / 'Falcon-Compact.svg').read_text(), (SRC / 'Falcon-Micro.svg').read_text()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/chromium')
        pg = b.new_page()
        png = lambda svg, s, tile=False: Image.open(io.BytesIO(render(pg, svg, s, tile)))
        frames = [png(micro, s) for s in (16, 32, 48)]
        frames[2].save(R / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=frames[:2])
        png(compact, 180, True).convert('RGB').save(img / 'apple-touch-icon.png', optimize=True)  # iOS wants opaque
        for s in (192, 512):
            png(compact, s, True).save(img / f'icon-{s}.png', optimize=True)
        b.close()
    print('ok')
