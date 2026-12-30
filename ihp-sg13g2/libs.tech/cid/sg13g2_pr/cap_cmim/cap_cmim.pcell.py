from cid.layout import length, pcell, um

from sg13g2 import rings
from sg13g2.mim import capacitance
from sg13g2.rules import TM1_a, TV1_a, TV1_d, Mim_c, Mim_d
from sg13g2.shapes import grid, grown, middle, rect, row

SPACE = um(0.84)                            # Vmim to Vmim


@pcell
def draw(c, w: length(min=um(1.14), label="Width", help="w") = um(6.99),
         l: length(min=um(1.14), label="Length", help="l") = um(6.99),
         guardRingType: rings.EITHER = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The MIM capacitor: MIM on Metal5, and TopMetal1 over it by Vmim."""
    plate = 0, 0, w, l
    xs, ys = (row(Mim_d, side - Mim_d, TV1_a, SPACE) for side in (w, l))
    for x in xs:
        for y in ys:
            c.rect("Vmim", (x, y), (x + TV1_a, y + TV1_a))
    (x1, x2), (y1, y2) = _top(xs, w), _top(ys, l)
    rect(c, "MIM", plate)
    rect(c, "Metal5", grown(plate, Mim_c))
    rect(c, "TopMetal1", (x1, y1, x2, y2))
    for text, anchor in (f"c={capacitance(w, l)}", "s"), ("cmim", "n"):
        c.text("TEXT", text, middle(plate), min(w, l) // 10, anchor, "R90")
    rings.around(c, guardRingType, guardRingDistance)


def _top(cuts, side):
    """TopMetal1 over the cuts, and at least as wide as it must be."""
    least = grid((side - TM1_a) // 2)
    return min(cuts[0] - TV1_d, least), max(cuts[-1] + TV1_a + TV1_d, least + TM1_a)
