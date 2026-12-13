"""AE monogram geometry, one source of truth. Prints SVG variants into brand/out/.

Construction (viewBox 0 0 64 56):
  A: thin left leg + thick right leg meeting at a sharp apex.
  X: a thick reverse diagonal crosses the right leg.
  E: three hairline bars; the middle one doubles as the A crossbar.
"""
from pathlib import Path

W, H = 64, 56
APEX = (24.0, 1.0)

def leg(top, bottom, w_top, w_bot):
    (tx, ty), (bx, by) = top, bottom
    return [(tx - w_top / 2, ty), (tx + w_top / 2, ty), (bx + w_bot / 2, by), (bx - w_bot / 2, by)]

def bar(x0, x1, y, h):
    return [(x0, y - h / 2), (x1, y - h / 2), (x1, y + h / 2), (x0, y + h / 2)]

def _hit(p1, d1, p2, d2):
    """Intersection of lines p1 + t*d1 and p2 + s*d2."""
    den = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])

def a_shape(left_foot, right_foot, t_left, t_right):
    """A as one polygon: uniform-width legs, sharp outer apex, mitred inner apex."""
    ax, ay = APEX
    lo = (left_foot[0] - t_left / 2, left_foot[1]); li = (left_foot[0] + t_left / 2, left_foot[1])
    ro = (right_foot[0] + t_right / 2, right_foot[1]); ri = (right_foot[0] - t_right / 2, right_foot[1])
    dl = (ax - lo[0], ay - lo[1]); dr = (ro[0] - ax, ro[1] - ay)
    inner = _hit(li, dl, ri, dr)
    return [lo, APEX, ro, ri, inner, li]

def shapes(bold=False):
    # hairlines thicken for small sizes: False = display, "medium" = UI (24-40px), True = icon (<=32px tiles)
    thin, bar_h = {False: (2.6, 1.7), "medium": (3.6, 2.7), True: (4.4, 4.0)}[bold]
    return [
        a_shape((2.8, 54.0), (45.5, 47.8), thin, 5.6),  # A: thin left leg, thick right leg
        leg((37.6, 7.2), (17.6, 55.5), 5.4, 5.4),       # reverse diagonal, thick
        bar(34.9, 63.0, 7.2, bar_h),                    # E top
        bar(12.0, 58.0, 28.5, bar_h),                   # E middle / A crossbar
        bar(23.4, 61.0, 47.8, bar_h),                   # E bottom
    ]

def path_d(bold=False):
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    return "".join("M" + "L".join(f"{f(x)} {f(y)}" for x, y in poly) + "Z" for poly in shapes(bold))

GRAD = {
    "dark": ("#a5b4fc", "#818cf8", "#a78bfa"),   # indigo-300 -> indigo-400 -> violet-400
    "light": ("#4f46e5", "#4338ca", "#6d28d9"),  # indigo-600 -> indigo-700 -> violet-700
}

def svg(variant="dark", bold=False, size=None, cls=None, bg=None, title=True):
    d = path_d(bold)
    attrs = f'viewBox="0 0 {W} {H}"'
    if size: attrs += f' width="{size}" height="{round(size * H / W)}"'
    if cls: attrs += f' class="{cls}"'
    head = f'<svg xmlns="http://www.w3.org/2000/svg" {attrs}' + (' role="img" aria-label="AE monogram">' if title else ' aria-hidden="true" focusable="false">')
    if variant in GRAD:
        a, b, c = GRAD[variant]
        gid = f"ae-{variant}"
        body = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="64" y2="56" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient></defs>'
                f'<path fill="url(#{gid})" d="{d}"/>')
    else:
        fill = {"mono": "currentColor", "white": "#ffffff", "black": "#09090b"}[variant]
        body = f'<path fill="{fill}" d="{d}"/>'
    return head + body + "</svg>"

if __name__ == "__main__":
    out = Path(__file__).with_name("out"); out.mkdir(exist_ok=True)
    for v in ["dark", "light", "mono", "white", "black"]:
        (out / f"ae-mark-{v}.svg").write_text(svg(v) + "\n")
        (out / f"ae-mark-{v}-small.svg").write_text(svg(v, bold=True) + "\n")
    print(path_d())
