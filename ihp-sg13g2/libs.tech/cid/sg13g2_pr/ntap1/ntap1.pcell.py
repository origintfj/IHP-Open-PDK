from cid.layout import length, pcell, um
from sg13g2_parts import WELL_TAP, diffusion, grown, rect


@pcell
def draw(c, w: length(min=um(0.78), label="Width", help="w") = um(0.78),
         l: length(min=um(0.78), label="Length", help="l") = um(0.78)):
    """The N well's contact, w by l."""
    diffusion(c, w, l)
    for layer in ("NWell", "nBuLay"):
        rect(c, layer, grown((0, 0, w, l), WELL_TAP))
    c.label("TEXT", "well", (0, 0))                     # what LVS knows it by
