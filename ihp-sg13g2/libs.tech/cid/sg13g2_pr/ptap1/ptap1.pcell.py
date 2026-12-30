from cid.layout import pcell, um

from sg13g2 import taps
from sg13g2.rules import pSD_c1
from sg13g2.shapes import grown, rect

W, L = taps.sides(taps.TIE)


@pcell
def draw(c, w: W = um(0.78), l: L = um(0.78)):
    """A tie to the substrate."""
    box = 0, 0, w, l
    rect(c, ("Metal1", "pin"), taps.tie(c, box, "sub!", "Substrate"))
    rect(c, "Substrate", box)
    rect(c, "pSD", grown(box, pSD_c1))
