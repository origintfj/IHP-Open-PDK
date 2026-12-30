from cid.layout import length, pcell, um

from sg13g2.rules import M1_c1, Cnt_a, Cnt_b, Cnt_b1, Cnt_b1_nr, pSD_c
from sg13g2.shapes import cuts, grid, grown, middle, rect, ring

IN = um(0.02)                               # Metal1 in from the edges of Activ
RING = um(0.35)                             # the width of the substrate tie


@pcell
def draw(c, w: length(min=um(0.3), max=um(2), label="Width", help="w") = um(0.7),
         l: length(min=um(0.68), max=um(1000), label="Length", help="l") = um(2)):
    """The pnp transistor of P+ Activ in an NWell on nBuLay: PLUS its emitter,
    MINUS the well around that, and TIE the substrate around them."""
    emitter = grown((0, 0, 0, 0), grid(w // 2), grid(l // 2))
    rect(c, "Activ", emitter)
    implant = grown(emitter, um(0.21), pSD_c)
    rect(c, "pSD", implant)
    plus = grown(emitter, -IN)
    rect(c, "Metal1", plus)
    many = (Cnt_b1_nr + 1) * Cnt_a + Cnt_b1_nr * Cnt_b + 2 * M1_c1
    space = Cnt_b1 if min(plus[2] - plus[0], plus[3] - plus[1]) >= many else Cnt_b
    cuts(c, "Cont", grown(plus, -M1_c1), space=space)

    # The well's tie, with contacts on both sides.
    inner = grown(implant, pSD_c)
    side = max(emitter[2], um(0.3))
    outer = grown(inner, side, um(0.29))
    _between(c, "Activ", inner, outer)
    inner, metal = grown(inner, IN), grown(outer, -IN)
    _between(c, "Metal1", inner, metal)
    minus = metal[0], inner[1], inner[0], inner[3]
    for box in minus, (inner[2], inner[1], metal[2], inner[3]):
        cuts(c, "Cont", grown(box, -M1_c1), space=space)
    buried = grown(outer, um(0.05))
    rect(c, "nBuLay", buried)
    well = grown(buried, um(0.26))
    rect(c, "NWell", well)

    # The substrate's.
    around = grown(well, um(0.5))
    ring(c, "pSD", grown(around, um(0.75)), um(0.75))
    outer = grown(around, um(0.2) + RING)
    ring(c, "Activ", outer, RING)
    ring(c, "Metal1", outer, RING)
    x1, y1, x2, y2 = outer
    tie = x1, y2 - RING, x2, y2
    for box in tie, (x1, y1, x2, y1 + RING):
        cuts(c, "Cont", grown(box, um(-0.095)))
    for x in x1, x2 - RING:
        cuts(c, "Cont", grown((x, y1 + RING, x + RING, y2 - RING), um(-0.095), um(-0.085)))

    size = min(grid(w // 2), 2 * RING)
    for name, box, size, orient in (("PLUS", plus, size, "R90"), ("MINUS", minus, size, "R90"),
                                    ("TIE", tie, 2 * RING, "R0")):
        rect(c, ("Metal1", "pin"), box)
        c.text("TEXT", name, middle(box), size, orient=orient)
    c.text("TEXT", "pnpMPA", (0, (well[1] + around[1]) // 2), um(0.5))


def _between(c, layer, inner, outer):
    """A ring, its sides as wide as they come."""
    x1, y1, x2, y2 = outer
    a1, b1, a2, b2 = inner
    for box in (x1, y1, x2, b1), (x1, b2, x2, y2), (x1, b1, a1, b2), (a2, b1, x2, b2):
        rect(c, layer, box)
