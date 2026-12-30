from math import cos, floor, pi, sin, sqrt

from cid.layout import boolean, choice, length, pcell, real, um

from sg13g2.rules import GRID, METALS, TV1_a, TV1_b, TV2_a, TV2_b, V1_a, V1_b, Vn_a, Vn_b
from sg13g2.shapes import between, cuts, grown, spread


def _grid(v):
    """v, a fraction maybe, on the grid: down to it, unless what is missing to
    the next point is no more than a rounding error."""
    return (floor(v) + GRID // 1000) // GRID * GRID


TOPS = {"TM1": "TopMetal1", "TM2": "TopMetal2"}
BOTTOMS = {**{str(i + 1): metal for i, metal in enumerate(METALS[:5])}, "TM1": "TopMetal1"}
VIAS = {"Metal1": ("Via1", V1_a, V1_b), "Metal2": ("Via2", Vn_a, Vn_b), "Metal3": ("Via3", Vn_a, Vn_b),
        "Metal4": ("Via4", Vn_a, Vn_b), "Metal5": ("TopVia1", TV1_a, TV1_b), "TopMetal1": ("TopVia2", TV2_a, TV2_b)}

LEAST = um(10)                              # a pad's width and height
OVER = um(1.4)                              # Pad.gR: the metals past the vias
STRIPE = {"TM1": _grid(OVER + TV1_a / sqrt(2)), "TM2": 2 * _grid(OVER + TV2_a / sqrt(2))}   # the rings' width
PASSIV = um(2.1)                            # Pas.c: the metal past the opening
FLIP_CHIP = um(10)                          # and that of a Flip Chip's pad
FILL = um(10)                               # free of fill past the pad
APART = 4                                   # the spaces between the vias of a filled pad
POINTS = 16                                 # of a circle, in a quarter


@pcell
def draw(c, shape: choice("octagon", "square", "circle", label="Shape") = "octagon",
         diameter: length(min=LEAST, label="Diameter", help="Of the longer side") = um(80),
         hwquota: real(min=0.01, max=100, label="Height / width") = 1,
         topMetal: choice(*TOPS, label="Top metal") = "TM2",
         stack: boolean(label="Metals below", help="Down to the bottom metal, as rings") = True,
         bottomMetal: choice(*BOTTOMS, label="Bottom metal") = "3",
         fill: boolean(label="Fill the metals below", help="With vias all over, not only a ring of them") = False,
         FlipChip: boolean(label="Flip Chip", help="For a solder bump: an octagon or a circle") = False,
         addFillerEx: boolean(label="No metal fill around", help="addFillerEx") = False,
         padType: choice("bondpad", "probepad", label="Pad type") = "bondpad",
         passEncl: length(min=0, label="Metal past the opening", help="Of a probe pad") = PASSIV):
    """A pad to bond or to probe: the top metal, open to the air, on rings or
    plates of the metals below."""
    rx = ry = _grid(diameter // 2)
    if hwquota > 1:
        rx = _grid(rx / hwquota)
    else:
        ry = _grid(ry * hwquota)
    if 2 * min(rx, ry) < LEAST:
        raise ValueError(f"hwquota: the pad would be narrower than {LEAST / um(1):g} µm")
    if FlipChip and shape == "square":
        raise ValueError("shape: a Flip Chip's pad is an octagon or a circle")
    top, bottom = METALS.index(TOPS[topMetal]), METALS.index(BOTTOMS[bottomMetal])
    if stack and bottom >= top:
        raise ValueError(f"bottomMetal: {METALS[bottom]} is not below {METALS[top]}")

    def outline(by, up=0):
        return _outline(shape, rx + by, ry + by, up)

    up = GRID if shape == "octagon" else 0  # the metal is this much taller, for its slanted sides' width
    pad = outline(0, up)
    c.polygon(METALS[top], pad)
    if padType == "bondpad":
        c.polygon(("dfpad", "sbump" if FlipChip else "drawing"), pad)
    past = passEncl if padType == "probepad" else FLIP_CHIP if FlipChip else PASSIV
    if past >= min(rx, ry):
        raise ValueError("diameter: nothing would be left of the opening")
    c.polygon("Passiv", outline(-past))
    if addFillerEx:
        for layer in ("Activ", "GatPoly", *METALS[:top + 1]):
            c.polygon((layer, "nofill"), outline(FILL))
    if not stack:
        return

    stripe = STRIPE[topMetal]
    hole = outline(-stripe)
    for i in range(bottom, top):
        metal = METALS[i]
        if fill:
            c.polygon(metal, pad)
            _filled(c, VIAS[metal], hole if shape != "square" else outline(-stripe - um(4)), i % 2)
        else:
            between(c, metal, pad, hole)
        AROUND[shape](c, VIAS[metal], rx, ry, stripe)


def _outline(shape, rx, ry, up=0):
    """A pad's corners, from the middle of its right side on."""
    if shape == "square":
        corner = [(rx, ry)]
    elif shape == "octagon":
        off = _off(rx, ry)
        corner = [(rx, ry + up - off), (rx - off, ry + up)]
    else:
        r = min(rx, ry)
        ways = [pi / 2 * i / POINTS for i in range(POINTS + 1)]
        corner = [(rx - r + _near(r * cos(a)), ry - r + _near(r * sin(a))) for a in ways]
    left = [(-x, y) for x, y in corner[::-1]]
    points = [(rx, 0), *corner, *left, *((x, -y) for x, y in left[::-1]), *((x, -y) for x, y in corner[::-1])]
    return list(dict.fromkeys(points))


def _off(rx, ry):
    """What an octagon's corners take off its sides."""
    return _grid(min(rx, ry) * (2 - sqrt(2)))


def _near(v):
    """v, to the nearest of the grid."""
    return round(v / GRID) * GRID


def _filled(c, via, hole, odd):
    """Vias all over the hole, those of every other layer between the others."""
    cut, size, space = via
    xs, ys = zip(*hole)
    x1, y1, x2, y2 = grown((min(xs), min(ys), max(xs), max(ys)), -odd * 2 * space)
    edges = list(zip(hole, hole[1:] + hole[:1]))

    def inside(x, y):
        return all((bx - ax) * (y - ay) >= (by - ay) * (x - ax) for (ax, ay), (bx, by) in edges)

    for x in spread(x1, x2, size, APART * space):
        for y in spread(y1, y2, size, APART * space):
            if all(inside(px, py) for px in (x, x + size) for py in (y, y + size)):
                c.rect(cut, (x, y), (x + size, y + size))


def _four(c, cut, x, y, size):
    """A via, and its mirror images."""
    for x1 in (x, -x - size):
        for y1 in (y, -y - size):
            c.rect(cut, (x1, y1), (x1 + size, y1 + size))


def _octagon(c, via, rx, ry, stripe):
    cut, size, space = via
    off = _off(rx, ry)
    for x in (-rx, rx - stripe):
        box = x, -ry + off + space, x + stripe, ry - off - space
        cuts(c, cut, grown(box, space - stripe // 2, 0), size, space)
    for y in (-ry, ry - stripe):
        box = -rx + off + space, y, rx - off - space, y + stripe
        cuts(c, cut, grown(box, 0, space - stripe // 2), size, space)
    x, y = -rx + _grid(stripe / sqrt(2)), ry - off
    while y <= ry - stripe // 2 - 3 * size // 2 - space:
        _four(c, cut, x, y, size)
        step = size + _grid(space / sqrt(2)) + GRID
        x, y = x + step, y + step


def _square(c, via, rx, ry, stripe):
    cut, size, space = via
    beside = _grid((stripe - size) // 2)
    for y in (-ry, ry - stripe):
        cuts(c, cut, grown((-rx, y, rx, y + stripe), -beside), size, space)
    for x in (-rx, rx - stripe):
        cuts(c, cut, grown((x, -ry, x + stripe, ry), -beside, -beside - size - space - 2 * GRID), size, space)


def _circle(c, via, rx, ry, stripe):
    cut, size, space = via
    r = min(rx, ry)
    n = floor(pi * (2 * r - stripe) / ((size + space) * 1.25))
    middle = r - stripe / 2
    vias = [tuple(_grid(middle * f((i + 0.5) * 2 * pi / n) - size / 2) for f in (cos, sin)) for i in range(n)]
    if rx == ry:
        for x, y in vias:
            c.rect(cut, (x, y), (x + size, y + size))
        return
    for x, y in vias[:n // 4]:
        _four(c, cut, x + rx - r, y + ry - r, size)
    beside = _grid((stripe - size) // 2) - GRID
    if rx > ry:
        for y in (-ry, ry - stripe):
            cuts(c, cut, grown((ry - rx, y, rx - ry, y + stripe), -space // 2, -beside), size, space)
    else:
        for x in (-rx, rx - stripe):
            cuts(c, cut, grown((x, rx - ry, x + stripe, ry - rx), -beside, -space // 2), size, space)


AROUND = {"octagon": _octagon, "square": _square, "circle": _circle}
