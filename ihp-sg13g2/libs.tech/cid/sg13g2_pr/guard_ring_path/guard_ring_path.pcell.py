from cid.layout import centreline, choice, pcell, um

from sg13g2 import rings


@pcell
def draw(c, type: choice("nwell", "psub", label="Guard Ring Type") = "psub",
         path: centreline(rings.WIDTH, label="Path", help="Its vertices, all the way round if the last is the first; "
                          "across and up only") = [(0, 0), (um(3), 0)]):
    """A guard ring to an nwell or the substrate, along a path."""
    rings.strip(c, type, path)
