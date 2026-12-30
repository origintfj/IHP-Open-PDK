from cid.layout import pcell, um

from sg13g2 import taps
from sg13g2.rules import M1_c1, NW_e
from sg13g2.shapes import grown, rect

W, L = taps.sides(taps.TIE)


@pcell
def draw(c, w: W = um(0.78), l: L = um(0.78)):
    """A tie to an NWell."""
    box = 0, 0, w, l
    metal = taps.tie(c, box, "well", "NWell")
    rect(c, ("Metal1", "pin"), grown(metal, 0, M1_c1))
    rect(c, ("NWell", "pin"), box)
    for layer in "NWell", "nBuLay":
        rect(c, layer, grown(box, NW_e))
