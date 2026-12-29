from cid.layout import length, pcell, um
from sg13g2_parts import TAP_IMPLANT, diffusion, grown, rect


@pcell
def draw(c, w: length(min=um(0.78), label="Width", help="w") = um(0.78),
         l: length(min=um(0.78), label="Length", help="l") = um(0.78)):
    """The substrate's contact, w by l."""
    diffusion(c, w, l)
    rect(c, "pSD", grown((0, 0, w, l), TAP_IMPLANT))
    rect(c, "Substrate", (0, 0, w, l))
    c.label("TEXT", "sub!", (0, 0))                     # what LVS knows it by
