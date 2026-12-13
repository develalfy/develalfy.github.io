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

def _edge_x(p, q, y):
    """x on segment p->q at height y."""
    return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])

def shapes(bold=False):
    # hairlines thicken for small sizes: False = display, "medium" = UI (24-40px), True = icon (<=32px tiles)
    thin, bar_h = {False: (2.4, 1.7), "medium": (3.6, 2.7), True: (5.0, 4.0)}[bold]
    thick = 6.2
    A = a_shape((2.8, 54.0), (45.5, 47.8), thin, thick)
    spine = leg((37.6, 7.2), (17.6, 55.5), thick, thick)
    # middle bar: top edge passes through the point where the spine's right edge
    # crosses the A's inner right edge, so no sliver of background shows above it
    cross = _hit(spine[1], (spine[2][0] - spine[1][0], spine[2][1] - spine[1][1]),
                 A[4], (A[3][0] - A[4][0], A[3][1] - A[4][1]))
    y0 = cross[1] - .05; y1 = y0 + bar_h
    lo, ap = A[0], A[1]  # left leg outer edge: foot -> apex
    mid = [(_edge_x(lo, ap, y0), y0), (58.0, y0), (58.0, y1), (_edge_x(lo, ap, y1), y1)]  # flush with the leg
    return [
        A,
        spine,
        bar(31.9, 63.0, 7.2, bar_h),   # E top, overhangs the spine like the banner
        mid,                           # E middle / A crossbar
        bar(23.4, 61.0, 47.8, bar_h),  # E bottom
    ]

def path_d(bold=False):
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    return "".join("M" + "L".join(f"{f(x)} {f(y)}" for x, y in poly) + "Z" for poly in shapes(bold))

GRAD = {
    "dark": ("#a5b4fc", "#818cf8", "#a78bfa"),   # UI sizes: indigo-300 -> indigo-400 -> violet-400
    "deep": ("#a5b4fc", "#6366f1", "#8b5cf6"),   # large art: deeper indigo, matches the banner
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
        fill = {"mono": "currentColor", "white": "#ffffff", "black": "#09090b", "solid": "#a5b4fc"}[variant]
        body = f'<path fill="{fill}" d="{d}"/>'
    return head + body + "</svg>"

if __name__ == "__main__":
    out = Path(__file__).with_name("out"); out.mkdir(exist_ok=True)
    for v in ["dark", "light", "mono", "white", "black"]:
        (out / f"ae-mark-{v}.svg").write_text(svg(v) + "\n")
        (out / f"ae-mark-{v}-small.svg").write_text(svg(v, bold=True) + "\n")
    print(path_d())


def _check():
    for bold in (False, "medium", True):
        A, spine, top, mid, bot = shapes(bold)
        # left end of the middle bar sits on the A's outer left edge (no stub)
        for (x, y) in (mid[0], mid[3]):
            assert abs(x - _edge_x(A[0], A[1], y)) < 1e-9
        # bar top is at/above the spine x A-inner crossing (no gap triangle)
        cross = _hit(spine[1], (spine[2][0] - spine[1][0], spine[2][1] - spine[1][1]), A[4], (A[3][0] - A[4][0], A[3][1] - A[4][1]))
        assert mid[0][1] <= cross[1]
        assert top[0][0] < spine[0][0]  # top bar overhangs the spine
    return "ok"
