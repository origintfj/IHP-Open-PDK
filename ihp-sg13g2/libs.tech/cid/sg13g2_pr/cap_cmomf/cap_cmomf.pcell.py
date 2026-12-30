from cid.layout import pcell, um

from sg13g2 import mom
from sg13g2.rules import V1_a, V1_b
from sg13g2.shapes import grid, row

# A finger's width, its space, and by how much a frame's side that is wider
# than so much is narrowed.
METAL1 = um(0.16), um(0.18), um(0.3), um(0.04)
OTHERS = um(0.2), um(0.21), um(0.39), um(0.03)

VIA = um(0.2)                               # a frame's side over its vias
VIA1 = um(0.005)                            # and Metal1's past that, all round
PIN = um(0.2)


@pcell
def draw(c, w: mom.WIDTH = um(5), l: mom.LENGTH = um(5), mmin: mom.BOTTOM = 1, mmax: mom.TOP = 5,
         subblock: mom.BLOCK = False):
    """The fringe MOM capacitor: on every metal a frame, its left and bottom
    PLUS and its right and top MINUS, and fingers in it from both, up and down
    on one metal and across on the next."""
    metals, vias = mom.metals(mmin, mmax)
    below = 0, 0                            # the frame's sides on the metal below
    for i, metal in enumerate(metals):
        width, space, wide, less = METAL1 if metal == "Metal1" else OTHERS
        inset = VIA1 if metal == "Metal2" else 0
        across = i % 2
        side, length = (w, l) if across else (l, w)         # past the fingers, and along them

        def rect(a1, b1, a2, b2):
            p, q = (grid(a1), grid(b1)), (grid(a2), grid(b2))
            c.rect(metal, p[::-1], q[::-1]) if across else c.rect(metal, p, q)

        # The frame: thin at the fingers' ends, and at its sides with half of
        # what the fingers leave over.
        thin = VIA + (inset if i else 0)
        if metal == "Metal1":
            thin = VIA + 2 * VIA1 if vias else width
        n = max((side - 2 * thin - space) // (width + space), 0)
        thick = (side - space - n * (width + space)) // 2
        start = thick + space
        if thick > wide:
            thick -= less
        rect(0, 0, thick, length)
        rect(side - thick, 0, side, length)
        rect(0, 0, side - start, thin)
        rect(start, length - thin, side, length)

        end = thin + space + inset
        for k in range(n):
            a = start + k * (width + space)
            if k % 2 == across:
                rect(a, 0, a + width, length - end)
            else:
                rect(a, end, a + width, length)

        sides = (thin, thick) if across else (thick, thin)
        if i:
            x, y = (max(both) + space for both in zip(sides, below))
            for box in ((x + width, inset, l - x - width, inset + VIA), (x + width, w - inset - VIA, l - x, w - inset),
                        (inset, y, inset + VIA, w - y - width), (l - inset - VIA, y + width, l - inset, w - y)):
                _vias(c, vias[i - 1], *map(grid, box))
        below = sides

    # The pins, on the top metal's left and top.
    x1, y2 = (0, w - start) if across else (start, w)
    x, y = grid((grid(x1) + l - PIN) // 2), grid((grid(y2) - PIN) // 2)
    c.rect((metal, "pin"), (0, y), (min(grid(sides[0]), PIN), y + PIN))
    c.rect((metal, "pin"), (x, w - min(sides[1], PIN)), (x + PIN, w))

    mom.mark(c, "momf", (0, 0, l, w), subblock)
    density = (0.372 if mmin == 1 else 0.305) + 0.305 * len(vias)               # fF/um2
    c.text("TEXT", f"cap_cmomf C={density * (l / um(1)) * (w / um(1)):.3f}fF", (0, -um(0.5)), um(0.25), "w")


def _vias(c, layer, x1, y1, x2, y2):
    for x in row(x1, x2, V1_a, V1_b):
        for y in row(y1, y2, V1_a, V1_b):
            c.rect(layer, (x, y), (x + V1_a, y + V1_a))
