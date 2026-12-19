"""Brand asset build: A mark include, icons, OG image.

env -u PYTHONPATH python3 _brand/falcon.py   # falcon web assets from the original artwork
env -u PYTHONPATH python3 _brand/build.py    # everything below
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import amark

HERE = Path(__file__).parent
REPO = HERE.parent
BRAND = REPO / "assets/brand"
FONTS = (REPO / "assets/fonts").as_uri()
FALCON = (BRAND / "falcon-master.png").as_uri()
OBSIDIAN, GOLD, BLUE, IVORY = "#111111", "#D4AF37", "#0F386E", "#F9F7F4"

# ── SVGs ────────────────────────────────────────────────────────
(BRAND / "a-mark-gold.svg").write_text(amark.svg(GOLD) + "\n")
(BRAND / "a-mark-obsidian.svg").write_text(amark.svg(OBSIDIAN) + "\n")
(BRAND / "a-mark-ivory.svg").write_text(amark.svg(IVORY) + "\n")
(BRAND / "a-mark-mono.svg").write_text(amark.svg("currentColor") + "\n")
# navbar/footer include: decorative, the link carries the accessible name
(REPO / "_includes/monogram.svg").write_text(amark.svg(GOLD, size=34, cls="mark") + "\n")

def tile_svg(size=None, pad=2.2, rx=7):
    """32x32 obsidian tile with the gold A; used for favicon.svg and app icons."""
    inner = amark.svg(GOLD).split(">", 1)[1].rsplit("</svg>", 1)[0]
    s = (32 - 2 * pad) / amark.VB[2]
    ty = (32 - amark.VB[3] * s) / 2 + .4          # optical centre: the A is top-light
    dims = f' width="{size}" height="{size}"' if size else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"{dims}>'
            f'<rect width="32" height="32" rx="{rx}" fill="{OBSIDIAN}"/>'
            f'<g transform="translate({pad} {ty:.2f}) scale({s:.5f})">{inner}</g></svg>')

(REPO / "assets/images/favicon.svg").write_text(tile_svg() + "\n")
(BRAND / "a-tile.svg").write_text(tile_svg() + "\n")

CSS = f"""
@font-face {{ font-family: G; src: url({FONTS}/Geist-Variable.woff2); font-weight: 100 900; }}
@font-face {{ font-family: M; src: url({FONTS}/GeistMono-Variable.woff2); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ background: {OBSIDIAN}; color: {IVORY}; font-family: G; position: relative; overflow: hidden; }}
.glow {{ position: absolute; border-radius: 50%; background: radial-gradient(closest-side, rgba(15,56,110,.75), rgba(15,56,110,.22) 55%, transparent); }}
.falcon {{ position: absolute; }}
"""

def page(w, h, body):
    return f"<html><head><style>{CSS}</style></head><body style='width:{w}px;height:{h}px'>{body}</body></html>"

def og():
    fw = 470; fx = 1200 - fw - 64; fy = (630 - fw * 1328 / 1550) / 2
    return page(1200, 630, f"""
<div class="glow" style="width:760px;height:760px;left:{fx + fw / 2 - 380}px;top:{315 - 380}px"></div>
<img class="falcon" src="{FALCON}" style="width:{fw}px;left:{fx}px;top:{fy:.0f}px">
<div style="position:absolute;left:72px;top:50%;transform:translateY(-50%);width:600px">
  <p style="font-size:28px;font-weight:600;letter-spacing:-.01em;margin-bottom:26px">Ashraf Elalfi</p>
  <h1 style="font-size:50px;line-height:1.08;letter-spacing:-.035em;font-weight:600">Backend systems at scale.<br><span style="color:{GOLD}">AI agents in production.</span></h1>
  <p style="margin-top:24px;font-size:23px;color:#cdc8bf">Senior Backend Engineer <span style="color:#5c574d;margin:0 .45em">•</span> 13+ years</p>
  <p style="margin-top:12px;font:400 21px M;color:{GOLD}">develalfy.me</p>
  <div style="margin-top:34px;width:220px;height:1px;background:linear-gradient(90deg,{GOLD},transparent);opacity:.6"></div>
</div>""")

def app_icon(size):
    """Home-screen icon: the full falcon on obsidian with the blue light (readable from ~120px)."""
    fw = size * .84
    return page(size, size, f"""
<div class="glow" style="width:{size * 1.1}px;height:{size * 1.1}px;left:{-size * .05}px;top:{-size * .05}px"></div>
<img class="falcon" src="{FALCON}" style="width:{fw}px;left:{(size - fw) / 2}px;top:{(size - fw * 1328 / 1550) / 2}px">""")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium")

    def shot(html, w, h, out, transparent=False):
        pg = b.new_page(viewport={"width": w, "height": h})
        tmp = HERE / "_render.html"; tmp.write_text(html)   # file:// so local fonts load
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(400)
        pg.screenshot(path=str(out), omit_background=transparent); pg.close()

    shot(og(), 1200, 630, REPO / "assets/images/og.png")
    shot(app_icon(180), 180, 180, REPO / "assets/images/apple-touch-icon.png")
    shot(app_icon(512), 512, 512, BRAND / "falcon-tile-512.png")
    for v, fill in [("gold", GOLD), ("ivory", IVORY), ("obsidian", OBSIDIAN)]:
        shot(f"<html><body style='margin:0;background:transparent'>{amark.svg(fill, size=1024)}</body></html>",
             1024, round(1024 * amark.VB[3] / amark.VB[2]), BRAND / f"a-mark-{v}-1024.png", transparent=True)
    shot(f"<html><body style='margin:0;background:transparent'>{tile_svg(64, rx=7)}</body></html>", 64, 64, HERE / "_fav64.png", transparent=True)
    b.close()

Image.open(HERE / "_fav64.png").save(REPO / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
(HERE / "_fav64.png").unlink(); (HERE / "_render.html").unlink()
print("ok")
