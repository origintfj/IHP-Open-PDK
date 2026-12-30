from cid.layout import box, choice, pcell, um

from sg13g2 import rings


@pcell
def draw(c, type: choice("nwell", "psub", label="Guard Ring Type") = "psub",
         box: box(label="Box", help="Through the middle of the ring") = (0, 0, um(3), um(3))):
    """A guard ring to an nwell or the substrate, along a box."""
    rings.box_ring(c, type, box)
