from cid.layout import length, pcell, um

from sg13g2.rules import METALS, Cnt_a, TV1_a, TV2_a, V1_a, Vn_a
from sg13g2.shapes import grown

STEP = um(4.2)                              # of the stairs at the corners, and the ring's width
STEPS = 4                                   # in each corner
METAL = um(7.2)                             # the metals' outer edge inside that of the opening
VIA = um(9.2)                               # and the vias'
SIZE = {"Cont": Cnt_a, "Via1": V1_a, "Via2": Vn_a, "Via3": Vn_a, "Via4": Vn_a, "TopVia1": TV1_a, "TopVia2": TV2_a}


@pcell
def draw(c, l: length(min=um(150), max=um(25000), label="Length", help="l: across") = um(400),
         w: length(min=um(150), max=um(32000), label="Width", help="w: up") = um(400),
         edgeBox: length(min=0, label="Boundary past the ring", help="edgeBox") = um(25)):
    """The seal around a chip: every metal and via in a ring, its corners stairs."""
    chip = 0, 0, l + 2 * edgeBox, w + 2 * edgeBox
    c.rect(("EdgeSeal", "boundary"), chip[:2], chip[2:])
    _ring(c, "Passiv", grown(chip, -edgeBox), STEP)
    for layer in ("Activ", "pSD", "EdgeSeal", *METALS):
        _ring(c, layer, grown(chip, -edgeBox - METAL), STEP)
    for layer in SIZE:
        _ring(c, layer, grown(chip, -edgeBox - VIA), SIZE[layer])

    _, _, x, y = (v / um(1) for v in chip)
    c.label("TEXT", f"Device registration size: x={x:.1f} um ; y={y:.1f} um Calculated area: {x * y / 1e6:.1e} sq mm",
            (um(5), um(5)))


def _ring(c, layer, outer, width):
    outside, inside = _stairs(outer), _stairs(grown(outer, -width))
    c.polygon(layer, outside + outside[:1] + inside[:1] + inside[::-1])


def _stairs(box):
    """The corners of a box, its own cut off in stairs."""
    x1, y1, x2, y2 = box
    down = [(i * STEP, (STEPS - i) * STEP) for i in range(STEPS + 1)]
    corner = [p for (x, y), (after, _) in zip(down, down[1:]) for p in ((x, y), (after, y))] + down[-1:]
    return ([(x1 + x, y1 + y) for x, y in corner] + [(x2 - x, y1 + y) for x, y in corner[::-1]]
            + [(x2 - x, y2 - y) for x, y in corner] + [(x1 + x, y2 - y) for x, y in corner[::-1]])
