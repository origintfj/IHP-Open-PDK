from cid.layout import choice, length, pcell, um

from sg13g2 import rings
from sg13g2.shapes import grid


@pcell
def draw(c, type: choice("nwell", "psub", label="Guard Ring Type", help="type") = "nwell",
         w: length(min=rings.LEAST, label="Width", help="w") = um(3.05),
         h: length(min=rings.LEAST, label="Height", help="h") = um(3.05)):
    """A guard ring to an nwell or the substrate, w by h over its Activ, its
    middle at the origin."""
    x, y = grid(w // 2), grid(h // 2)
    rings.guard_ring(c, type, (-x, -y, w - x, h - y))
