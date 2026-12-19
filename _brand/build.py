"""Social preview (assets/images/og.png) from the brand kit falcon.

env -u PYTHONPATH python3 _brand/build.py
Icons (favicon.ico, favicon-32.png, apple-touch-icon.png, header-falcon.png)
come from the owner's Alfy-Falcon kit as supplied; don't regenerate them here.
Web sizes of the hero falcon: falcon-{640,1120}.{avif,webp} + falcon-640.png,
resized from _brand/source/falcon-kit.png with PIL: ImageEnhance.Color(.85) on RGB (the kit's saturate filter, baked in), LANCZOS, webp q86, avif q70, sizes 400/640/1120.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
REPO = HERE.parent
FONTS = (REPO / "assets/fonts").as_uri()
FALCON = (HERE / "source/falcon-kit.png").as_uri()

OG = f"""<html><head><style>
@font-face {{ font-family: G; src: url({FONTS}/Geist-Variable.woff2); font-weight: 100 900; }}
@font-face {{ font-family: M; src: url({FONTS}/GeistMono-Variable.woff2); font-weight: 100 900; }}
@font-face {{ font-family: D; src: url({FONTS}/Manrope-Bold.woff2); font-weight: 700; }}
@font-face {{ font-family: A; src: url({FONTS}/AENameArabic-Medium.woff2); font-weight: 500; }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ width: 1200px; height: 630px; background: #0b0d10; color: #f9f7f4; font-family: G; position: relative; overflow: hidden; }}
.glow {{ position: absolute; left: 640px; top: 20px; width: 560px; height: 590px; background: radial-gradient(ellipse closest-side, rgba(16,52,166,.38), rgba(15,56,110,.4) 52%, transparent); }}
.falcon {{ position: absolute; left: 700px; top: 95px; width: 440px; filter: saturate(.85); }}
.copy {{ position: absolute; left: 72px; top: 50%; transform: translateY(-50%); width: 620px; }}
.name {{ display: flex; align-items: center; gap: 16px; font: 700 28px D; letter-spacing: -.02em; }}
.name span {{ font: 500 26px A; color: #e8ca78; padding-left: 16px; border-left: 1px solid #4a5260; }}
h1 {{ margin-top: 30px; font: 700 50px/1.08 D; white-space: nowrap; letter-spacing: -.045em; }}
h1 em {{ font-style: normal; color: #d4af37; display: block; }}
.meta {{ margin-top: 26px; font-size: 23px; color: #c1c6d0; }}
.url {{ margin-top: 12px; font: 400 21px M; color: #e8ca78; }}
.rule {{ width: 34px; height: 2px; background: #d4af37; }}
</style></head><body>
<div class="glow"></div><img class="falcon" src="{FALCON}">
<div class="copy">
  <div class="rule"></div>
  <p class="name" style="margin-top:22px">Ashraf Elalfi <span lang="ar" dir="rtl">أشرف الألفي</span></p>
  <h1>Backend systems at scale.<em>AI agents in production.</em></h1>
  <p class="meta">Senior Backend Engineer <span style="color:#4a5260;margin:0 .45em">•</span> 13+ years</p>
  <p class="url">develalfy.me</p>
</div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium")
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    tmp = HERE / "_render.html"; tmp.write_text(OG)   # file:// so local fonts load
    pg.goto(tmp.as_uri()); pg.wait_for_timeout(600)
    assert pg.evaluate("document.fonts.check('700 50px D') && document.fonts.check('500 26px A')"), "brand fonts not loaded"
    pg.screenshot(path=str(REPO / "assets/images/og.png"))
    b.close()
tmp.unlink()
print("ok")
