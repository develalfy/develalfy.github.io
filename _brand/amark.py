"""Simplified A mark for small sizes (nav, favicon, app icons).

Measured from the original artwork (_brand/source/falcon-original.jpg, 2048px
coordinates): the A legs and the two crossbar pieces, plus the chest chip as
the single nod to the falcon. Edit the numbers here, never the exported SVG.
"""
CX = 1023.0            # axis of symmetry
TOP, BASE = 393.0, 1587.0
SLOPE = 0.6045         # leg dx per dy (outer and inner edges are parallel)
LEG = 133.0            # horizontal leg width
CHIP = (1161.0, 104.0) # centre y, side

def _x(x_at_base, y):  # x on a left-leaning edge that passes through (x_at_base, BASE)
    return x_at_base + (BASE - y) * SLOPE

def _mirror(pts):
    return [(2 * CX - x, y) for x, y in pts]

def shapes():
    ob = CX - (BASE - TOP) * SLOPE                    # outer leg x at base
    ib = ob + LEG
    inner_top = BASE - (CX - ib) / SLOPE              # inner apex y
    a = [(CX, TOP), (2 * CX - ob, BASE), (2 * CX - ib, BASE), (CX, inner_top), (ib, BASE), (ob, BASE)]
    # crossbar: a bar along y 1290..1412 joined to an arm parallel to the leg
    arm_out, arm_in = 506.0, 641.0                    # arm x at base
    y0, y1, tip = 1290.0, 1412.0, 896.0
    bar = [(_x(arm_out, y0), y0), (tip, y0), (tip - (y1 - y0) * .7, y1),
           (_x(arm_in, y1), y1), (arm_in, BASE), (arm_out, BASE)]
    cy, s = CHIP
    chip = [(CX - s / 2, cy - s / 2), (CX + s / 2, cy - s / 2), (CX + s / 2, cy + s / 2), (CX - s / 2, cy + s / 2)]
    return [a, bar, _mirror(bar), chip]

VB = (ob := CX - (BASE - TOP) * SLOPE, TOP, 2 * (CX - ob), BASE - TOP)

def path():
    return "".join("M" + "L".join(f"{x - VB[0]:.1f} {y - VB[1]:.1f}" for x, y in p) + "Z" for p in shapes())

def svg(fill="#D4AF37", size=None, cls=None):
    w, h = VB[2], VB[3]
    dims = f' width="{size}" height="{size * h / w:.0f}"' if size else ""
    c = f' class="{cls}" aria-hidden="true" focusable="false"' if cls else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}"{dims}{c}><path fill="{fill}" d="{path()}"/></svg>'

if __name__ == "__main__":
    a, bar, bar_r, chip = shapes()
    assert abs(a[1][0] - CX - (CX - a[-1][0])) < 1e-6, "A not symmetric"
    assert a[3][1] > bar[0][1] - 700 and a[3][1] < CHIP[0] - CHIP[1] / 2, "inner apex must sit above the chip"
    assert bar[1][0] < CX - CHIP[1] / 2, "crossbar must not touch the chip"
    assert bar[-1][0] > a[4][0], "crossbar arm must sit inside the leg"
    print(svg(size=64))
