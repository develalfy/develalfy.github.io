"""Hand-drawn compact + micro falcon marks (128-unit grid) and every icon raster.

Geometry is redrawn from _brand/source/falcon-kit.png (x0.204): A with chevron crossbar,
spread wings, right-facing head, shield body with chip, tail point. No tracing, no raster.
Run: env -u PYTHONPATH python3 _brand/logo.py  (needs playwright + /usr/bin/chromium, PIL)
"""
from pathlib import Path
import io

R = Path(__file__).resolve().parent.parent
GOLD, HONEY, BLUE, LAPIS, INK = '#d4af37', '#e8ca78', '#0f386e', '#1034a6', '#0b0d10'

# Left-wing feathers (mirrored for the right): root centre, tip centre, root width, tip width.
# Broad blades fanning from the shoulder, like the kit's five tiers merged to four (two at micro size).
FEATHERS = {
    'compact': [((50, 46), (5, 9), 9, 13), ((48, 56), (3, 30), 9, 13),
                ((48, 65), (7, 50), 8, 12), ((50, 74), (17, 68), 7, 10)],
    'micro':   [((50, 48), (4, 12), 17, 24), ((50, 66), (8, 48), 14, 20)],
}


def blade(root, tip, w0, w1, inset=1.0):
    """Quad along root->tip with an angled (Egyptian) tip cut; inset<1 gives the inner stripe."""
    (x0, y0), (x1, y1) = root, tip
    dx, dy = x1 - x0, y1 - y0
    n = (dx * dx + dy * dy) ** .5
    px, py = -dy / n, dx / n
    h0, h1 = w0 * inset / 2, w1 * inset / 2
    cut = 4 * inset
    return [(x0 + px * h0, y0 + py * h0), (x1 + px * h1 + dx / n * cut, y1 + py * h1 + dy / n * cut),
            (x1 - px * h1, y1 - py * h1), (x0 - px * h0, y0 - py * h0)]


def mirror(pts):
    return [(128 - x, y) for x, y in pts]


def poly(pts, **a):
    d = ' '.join(f'{x:g},{y:g}' for x, y in pts)
    return f'<polygon points="{d}"{attrs(a)}/>'


def attrs(a):
    return ''.join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())


def svg(kind, tile=False):
    c = kind == 'compact'
    out = []
    if tile:
        out.append(f'<rect width="128" height="128" rx="26" fill="{INK}"/>')
        out.append('<g transform="translate(9 10) scale(.86)">')
    edge = dict(stroke=INK, stroke_width=3 if c else 4, stroke_linejoin='round', paint_order='stroke')
    # A: stencil outline with chevron crossbar, blue core line in the compact mark
    a = 'M64 9 L116 113 L92 113 L64 86 L36 113 L12 113 Z'
    out.append(f'<path d="{a}" fill="none" stroke="{INK}" stroke-width="{13 if c else 17}" stroke-linejoin="miter"/>')
    out.append(f'<path d="{a}" fill="none" stroke="{GOLD}" stroke-width="{8 if c else 12}" stroke-linejoin="miter"/>')
    if c:
        out.append(f'<path d="{a}" fill="none" stroke="{LAPIS}" stroke-width="2.2" stroke-linejoin="miter"/>')
    # wings: gold blades with a blue core, dark gaps between them
    for root, tip, w0, w1 in FEATHERS[kind]:
        for f in (lambda q: q, mirror):
            out.append(poly(f(blade(root, tip, w0, w1)), fill=GOLD, **edge))
            if c:
                out.append(poly(f(blade(root, tip, w0, w1, .34)), fill=LAPIS))
    # coverts: blue shoulders over the feather roots
    cov = [(64, 53), (57, 49), (47, 51), (42, 61), (46, 73), (55, 81), (64, 81)]
    for f in (lambda q: q, mirror):
        out.append(poly(f(cov), fill=BLUE, stroke=GOLD, stroke_width=2.6 if c else 3.5, stroke_linejoin='round'))
    # body shield down to the tail point
    body = [(64, 58), (72, 62), (74, 75), (71, 94), (64, 119), (57, 94), (54, 75), (56, 62)]
    out.append(poly(body, fill=LAPIS, stroke=GOLD, stroke_width=3 if c else 4, stroke_linejoin='round'))
    if c:
        out.append(f'<path d="M58 99 L64 105 L70 99 M60 108 L64 112 L68 108" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-linejoin="round"/>')
        out.append(f'<rect x="59" y="70" width="10" height="10" rx="1.5" fill="{INK}" stroke="{HONEY}" stroke-width="2"/>')
        out.append(f'<rect x="62.5" y="73.5" width="3" height="3" fill="{HONEY}"/>')
    # head, facing right: small skull, hooked beak, eye and the falcon's cheek mark
    head = 'M59 63 C57 55 57 48 60 43 C63 39 68 38 72 39 C76 40 78 42 80 45 L80 53 L75 54 C72 57 71 60 71 63 Z'
    out.append(f'<path d="{head}" fill="{BLUE}" stroke="{GOLD}" stroke-width="{2.6 if c else 3.6}" stroke-linejoin="round"/>')
    beak = 'M77 43 C83 42 87 45 88 50 C88 53 87 55 85 57 L84 53 L78 54 Z'
    out.append(f'<path d="{beak}" fill="{GOLD}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round" paint-order="stroke"/>')
    if c:
        out.append(f'<path d="M68 49 L66 57" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round"/>')
        out.append(f'<circle cx="72" cy="45" r="2" fill="{HONEY}"/>')
    else:
        out.append(f'<circle cx="71" cy="47" r="3" fill="{HONEY}"/>')
    if tile:
        out.append('</g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" role="img" aria-hidden="true">'
            + ''.join(out) + '</svg>\n')


def render(page, markup, px):
    page.set_viewport_size({'width': px, 'height': px})
    page.set_content(f'<style>*{{margin:0}}html,body{{background:transparent}}svg{{display:block;width:{px}px;height:{px}px}}</style>{markup}')
    return page.screenshot(omit_background=True)


if __name__ == '__main__':
    from PIL import Image
    from playwright.sync_api import sync_playwright
    brand, img = R / 'assets/brand', R / 'assets/images'
    compact, micro = svg('compact'), svg('micro', tile=True)
    (brand / 'falcon-mark.svg').write_text(compact)
    (brand / 'falcon-micro.svg').write_text(micro)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/chromium')
        pg = b.new_page()
        png = lambda m, s: Image.open(io.BytesIO(render(pg, m, s)))
        png(compact, 128).save(brand / 'falcon-mark-128.png', optimize=True)
        frames = [png(micro, s) for s in (16, 32, 48)]
        frames[2].save(R / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=frames[:2])
        big = svg('compact', tile=True)  # app icons get the detailed mark on the opaque tile
        for s, name in ((180, 'apple-touch-icon.png'), (192, 'icon-192.png'), (512, 'icon-512.png')):
            im = png(big.replace('rx="26"', 'rx="0"') if s == 180 else big, s)
            if s == 180:
                im = im.convert('RGB')  # iOS: opaque, it applies its own mask
            im.save(img / name, optimize=True)
        b.close()
    print('ok')
