from cid.layout import choice, pcell, um

from sg13g2 import mom
from sg13g2.rules import V1_a, V1_b, Mn_a, Mn_b
from sg13g2.shapes import grid

X, Y = um(0.84), um(0.89)                   # a cell of the array, which has two teeth
BAR = um(0.21)                              # a bar's width, and a tooth's
PAST = um(0.05)                             # a bar past the array
GAP = um(0.3)                               # the array to a pad
LANDING = um(0.31)
AREA = {1: 0.55, 2: 0.55, 3: 0.82, 4: 1.09, 5: 1.36}    # fF/um2, by how many metals


@pcell
def draw(c, w: mom.WIDTH = um(5), l: mom.LENGTH = um(5), mmin: mom.BOTTOM = 1, mmax: mom.TOP = 5,
         feed: choice("none", "same", "double", label="Feed", help="feed") = "double", subblock: mom.BLOCK = False):
    """The interdigitated MOM capacitor: on every metal, bars that are PLUS and
    MINUS in turn, with teeth between them. A feed joins each one's bars, on
    both sides or both on the same; without, that is for the user to do."""
    metals, vias = mom.metals(mmin, mmax)
    if feed == "same" and mmin == mmax:
        raise ValueError("both feeds on the same side take two metals")
    top, under = metals[-1], metals[-2:][0]
    columns, rows = l // X, w // Y
    width, height = columns * X, rows * Y
    pad = {"none": 0, "same": um(0.9), "double": um(0.6)}[feed]
    out = GAP + pad if pad else PAST        # the array to the cell's edge, at a feed
    up = {"none": 0, "same": BAR, "double": um(0.32)}[feed]
    right = width + (out if feed == "double" else PAST)
    ox, oy = (out - right) // 2, -height // 2           # the array's corner

    def rect(layer, x1, y1, x2, y2):
        c.rect(layer, (grid(ox + x1), grid(oy + y1)), (grid(ox + x2), grid(oy + y2)))

    def square(layer, x, y, size):
        rect(layer, x - size // 2, y - size // 2, x + size // 2, y + size // 2)

    def pin(metal, x, y):
        """Its middle there."""
        rect((metal, "pin"), x - Mn_a // 2, y - BAR // 2, x + Mn_a // 2, y + BAR // 2)

    # The bars.
    for j in range(rows + 1):
        minus = j % 2
        for metal in metals:
            x1, x2 = -PAST, width + PAST
            if feed == "double" and minus:
                x2 = right
            elif feed == "double" or feed == "same" and metal == (under if minus else top):
                x1 = -out
            rect(metal, x1, j * Y - BAR // 2, x2, j * Y + BAR // 2)

    # The teeth: from a bar up, and from the next one down.
    tooth = Y - BAR // 2 - Mn_b
    for i in range(columns):
        for j in range(rows):
            for x, y, way in (i * X, j * Y, 1), (i * X + X // 2, (j + 1) * Y, -1):
                for metal in metals:
                    rect(metal, x, min(y, y + way * tooth), x + BAR, max(y, y + way * tooth))
                for via in vias:
                    for at in y, y + way * (V1_a + V1_b):
                        square(via, x + BAR // 2, at, V1_a)

    left, across, middle = -GAP - pad // 2, width + GAP + pad // 2, height // 2
    if feed == "double":
        for x in left, across:
            rect(top, x - pad // 2, -up, x + pad // 2, height + up)
        for j in range(rows + 1):
            x = across if j % 2 else left
            for via, metal in zip(vias, metals):
                square(via, x, j * Y, V1_a)
                square(metal, x, j * Y, LANDING)
        pin(top, left, middle)
        pin(top, across, middle)
    elif feed == "same":
        for metal in top, under:
            rect(metal, -out, -up, -GAP, height + up)
            pin(metal, left, middle)
    else:
        pin(top, Mn_a // 2, 0)
        pin(top, width - Mn_a // 2, height)

    mom.mark(c, "mom", (grid(ox - out), grid(oy - up), grid(ox + right), grid(oy + height + up)), subblock)
    long = (height + 2 * BAR) / um(1)       # a pad
    farads = AREA[len(metals)] * (width / um(1)) * (height / um(1))
    farads += {"none": 0, "same": 0.1625 * long + 0.0916, "double": 0.152 * long}[feed]
    for text, anchor in (f"C={farads:.3f}fF", "s"), ("cap_cmomi", "n"):
        c.text("TEXT", text, (grid(ox + width // 2), grid(oy + middle)), min(w, l) // 10, anchor)
