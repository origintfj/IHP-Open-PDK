from cid.layout import integer, length, pcell, um

from sg13g2 import rings
from sg13g2.mos import mos

W, L = um(0.15), um(0.13)                   # the least


@pcell
def draw(c, w: length(min=W, label="Width", help="w, of all the fingers") = um(0.15),
         l: length(min=L, label="Length", help="l") = um(0.13),
         ng: integer(min=1, label="Number of Gates", help="ng") = 1,
         guardRingType: rings.NWELL = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The low-voltage PMOS transistor. IHP draws its pins on the drawing layers,
    over what is there: it has none."""
    mos(c, "pmos", w, l, ng, least=W, pins=False)
    rings.around(c, guardRingType, guardRingDistance)
