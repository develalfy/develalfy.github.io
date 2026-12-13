"""Brand asset build: mark variants, site icons, OG image, GitHub artwork.

python3 build.py  -> writes into the repo (assets/brand, icons, og.png) and ./github/
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import mark

HERE = Path(__file__).parent
REPO = Path.home() / "projects/develalfy.github.io"
BRAND = REPO / "assets/brand"
GH = HERE / "github"
FONTS = (REPO / "assets/fonts").as_uri()
BRAND.mkdir(exist_ok=True); GH.mkdir(exist_ok=True)

# ── SVG variants ────────────────────────────────────────────────
for v in ["dark", "deep", "light", "mono", "white", "black"]:
    (BRAND / f"ae-mark-{v}.svg").write_text(mark.svg(v) + "\n")
    (BRAND / f"ae-mark-{v}-ui.svg").write_text(mark.svg(v, bold="medium") + "\n")
(BRAND / "ae-mark-small-dark.svg").write_text(mark.svg("dark", bold=True) + "\n")
(BRAND / "ae-mark-small-light.svg").write_text(mark.svg("light", bold=True) + "\n")

# navbar include: decorative (the link carries the accessible name)
(REPO / "_includes/monogram.svg").write_text(
    mark.svg("dark", bold=True, size=32, cls="mark", title=False).replace('id="ae-dark"', 'id="ae-nav"').replace("url(#ae-dark)", "url(#ae-nav)") + "\n")

def tile_svg(variant="dark", rx=7, pad=1.8):
    """32x32 app tile: dark square + small mark, used for favicon.svg."""
    bg, stroke = ("#101014", "#26262d") if variant == "dark" else ("#ffffff", "#e4e4e7")
    inner = mark.svg("solid" if variant == "dark" else "light", bold=True, title=False).split(">", 1)[1].rsplit("</svg>", 1)[0]
    s = (32 - 2 * pad) / mark.W
    ty = (32 - mark.H * s) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
            f'<rect x=".5" y=".5" width="31" height="31" rx="{rx}" fill="{bg}" stroke="{stroke}"/>'
            f'<g transform="translate({pad} {ty:.2f}) scale({s:.4f})">{inner}</g></svg>')

(REPO / "assets/images/favicon.svg").write_text(tile_svg() + "\n")
(BRAND / "ae-tile-dark.svg").write_text(tile_svg() + "\n")
(BRAND / "ae-tile-light.svg").write_text(tile_svg("light") + "\n")

# ── shared motifs ───────────────────────────────────────────────
def circuit(w, h, y0, rows, x_end, color="#818cf8"):
    """Banner-style traces entering from the left edge: horizontal run, 45° jog, horizontal run, node."""
    out = []
    for i, (y, jog, x1) in enumerate(rows):
        y = y0 + y
        x2 = x1 + abs(jog)
        out.append(f'<path d="M0 {y} H{x1} L{x2} {y + jog} H{x_end - i * 18}" fill="none" stroke="{color}" stroke-opacity=".45" stroke-width="1"/>')
        out.append(f'<circle cx="{x1 * .45:.0f}" cy="{y}" r="2" fill="{color}"/>')
        out.append(f'<circle cx="{x_end - i * 18}" cy="{y + jog}" r="2.5" fill="{color}"/>')
    return f'<svg class="circuit" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true">{"".join(out)}</svg>'

BASE_CSS = f"""
@font-face {{ font-family: G; src: url({FONTS}/Geist-Variable.woff2); font-weight: 100 900; }}
@font-face {{ font-family: M; src: url({FONTS}/GeistMono-Variable.woff2); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ background: #09090b; color: #ededf0; font-family: G; position: relative; overflow: hidden; }}
.grid {{ position: absolute; inset: 0;
  background-image: linear-gradient(rgba(129,140,248,.07) 1px, transparent 1px), linear-gradient(90deg, rgba(129,140,248,.07) 1px, transparent 1px);
  background-size: 24px 24px; }}
.ring {{ position: absolute; border: 1px solid rgba(129,140,248,.28); border-radius: 50%; }}
.circuit {{ position: absolute; left: 0; }}
"""

def page(w, h, body, extra_css=""):
    return f"<html><head><style>{BASE_CSS}{extra_css}</style></head><body style='width:{w}px;height:{h}px'>{body}</body></html>"

def lockup(w, h, mark_size, mx, my, text_x, h1, meta_size, url_size, grid_mask, name=False):
    ring = mark_size * 1.32
    return page(w, h, f"""
<div class="grid" style="-webkit-mask-image:{grid_mask};mask-image:{grid_mask}"></div>
{circuit(int(mx + mark_size * .15), h, int(my + mark_size * .12), [(0, 26, int(mx * .42)), (int(mark_size * .32), 22, int(mx * .55)), (int(mark_size * .62), -20, int(mx * .48))], int(mx + mark_size * .12))}
<div class="ring" style="width:{ring:.0f}px;height:{ring:.0f}px;left:{mx - (ring - mark_size) / 2:.0f}px;top:{my + mark_size * mark.H / mark.W / 2 - ring / 2:.0f}px"></div>
<div style="position:absolute;left:{mx}px;top:{my}px">{mark.svg('deep', bold='medium', size=mark_size)}</div>
<div style="position:absolute;left:{text_x}px;top:50%;transform:translateY(-50%)">
  {f'<p style="font-size:{h1 * .52:.0f}px;font-weight:600;letter-spacing:-.01em;color:#fafafa;margin-bottom:{h1 * .5:.0f}px">Ashraf Elalfi</p>' if name else ''}
  <h1 style="font-size:{h1}px;line-height:1.06;letter-spacing:-.04em;font-weight:600">Backend systems at scale.<br><span style="color:#818cf8">AI agents in production.</span></h1>
  <p style="margin-top:{h1 * .42:.0f}px;font-size:{meta_size}px;color:#c2c2ca">Senior Backend Engineer <span style="color:#52525b;margin:0 .5em">•</span> 13+ years</p>
  <p style="margin-top:{meta_size * .5:.0f}px;font:400 {url_size}px M;color:#a78bfa">develalfy.me</p>
</div>""")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium")

    def shot(html, w, h, out, scale=1, transparent=False):
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        tmp = HERE / "_render.html"; tmp.write_text(html)
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(500)
        pg.screenshot(path=str(out), omit_background=transparent); pg.close()

    # transparent PNG exports
    for v in ["dark", "light", "white", "black"]:
        html = f"<html><body style='margin:0;background:transparent;width:1024px;height:896px'>{mark.svg(v, size=1024)}</body></html>"
        shot(html, 1024, 896, BRAND / f"ae-mark-{v}-1024.png", transparent=True)

    # app icons from the tile
    for size, out, rx in [(180, REPO / "assets/images/apple-touch-icon.png", 0), (512, BRAND / "ae-tile-dark-512.png", 7), (64, HERE / "_fav64.png", 7)]:
        svg = tile_svg(rx=rx).replace('viewBox="0 0 32 32"', f'viewBox="0 0 32 32" width="{size}" height="{size}"')
        shot(f"<html><body style='margin:0;background:transparent'>{svg}</body></html>", size, size, out, transparent=True)
    Image.open(HERE / "_fav64.png").save(REPO / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

    # social preview 1200x630
    og = lockup(1200, 630, 300, 120, 165, 540, 54, 24, 22,
                "radial-gradient(520px 420px at 270px 315px, #000 30%, transparent 75%)", name=True)
    shot(og, 1200, 630, REPO / "assets/images/og.png")
    shot(og, 1200, 630, GH / "social-preview-1280x640-src.png")  # same art, GitHub repo social card

    # GitHub profile README banner (displayed ~830px wide; rendered 2x)
    banner = lockup(1600, 400, 250, 150, 92, 560, 60, 26, 24,
                    "radial-gradient(480px 360px at 275px 200px, #000 30%, transparent 78%)")
    shot(banner, 1600, 400, GH / "profile-banner-1600x400@2x.png", scale=2)

    # GitHub avatar (shown in a circle)
    avatar = page(1000, 1000, f"""
<div class="grid" style="background-size:40px 40px;-webkit-mask-image:radial-gradient(circle at 50% 50%, #000 35%, transparent 70%)"></div>
<div class="ring" style="width:760px;height:760px;left:120px;top:120px"></div>
<div style="position:absolute;left:196px;top:{500 - 600 * mark.H / mark.W / 2:.0f}px">{mark.svg('deep', bold=True, size=600)}</div>""")
    shot(avatar, 1000, 1000, GH / "avatar-1000.png")
    b.close()

(HERE / "_fav64.png").unlink()
import shutil
shutil.copy(REPO / "assets/images/og.png", GH / "social-preview-1200x630.png")
(GH / "social-preview-1280x640-src.png").unlink()
print("ok")
