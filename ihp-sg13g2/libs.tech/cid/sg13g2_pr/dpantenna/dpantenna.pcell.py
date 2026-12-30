from cid.layout import pcell, um

from sg13g2 import rings, taps
from sg13g2.rules import NW_c, pSD_c
from sg13g2.shapes import grown, rect

W, L = taps.sides(taps.DIODE)


@pcell
def draw(c, w: W = um(0.78), l: L = um(0.78), addRecLayer: taps.RECOGNITION = True,
         guardRingType: rings.NWELL = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The antenna diode of P+ Activ in an NWell."""
    box = 0, 0, w, l
    taps.antenna(c, box, "dpant", addRecLayer)
    rect(c, "pSD", grown(box, pSD_c))
    rect(c, "NWell", grown(box, NW_c))
    rings.around(c, guardRingType, guardRingDistance)
