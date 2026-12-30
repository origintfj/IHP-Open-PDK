from cid.layout import box, choice, pcell, um

from sg13g2 import rings


@pcell
def draw(c, type: choice("nwell", "psub", label="Guard Ring Type") = "psub",
         box: box(label="Box", help="The outer edge of its Activ") = (0, 0, um(3), um(3))):
    """A guard ring to an nwell or the substrate, around a box."""
    x1, y1, x2, y2 = box
    if min(x2 - x1, y2 - y1) < rings.LEAST:
        raise ValueError(f"a guard ring is {rings.LEAST / um(1):g} µm or more across and up")
    rings.guard_ring(c, type, box)
