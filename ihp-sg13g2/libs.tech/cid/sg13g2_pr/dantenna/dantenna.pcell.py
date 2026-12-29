from cid.layout import length, pcell, um
from sg13g2_parts import diffusion, grown, rect


@pcell
def draw(c, w: length(min=um(0.48), label="Width", help="w") = um(0.78),
         l: length(min=um(0.48), label="Length", help="l") = um(0.78)):
    """The antenna diode N+ to the substrate, w by l."""
    diffusion(c, w, l)
    rect(c, ("Recog", "diode"), grown((0, 0, w, l), um(0.02)))
