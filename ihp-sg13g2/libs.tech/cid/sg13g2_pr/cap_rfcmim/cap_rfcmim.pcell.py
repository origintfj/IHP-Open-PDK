from cid.layout import length, pcell, um

from sg13g2.mim import capacitance
from sg13g2.rules import METALS, TV1_a, TV1_b, TV1_d, Mim_c, Mim_d
from sg13g2.shapes import cuts, grid, grown, middle, rect, ring

TIE = um(2)                                 # the ring's width, to the substrate
OUT = um(5.6)                               # the plate to the ring's outer edge
IN = OUT - TIE                              # and to its inner edge
OVER = um(0.36)                             # the ring past its contacts


@pcell
def draw(c, w: length(min=um(7), label="Width", help="w") = um(7),
         l: length(min=um(7), label="Length", help="l") = um(7),
         wfeed: length(min=um(3), label="Feed Width", help="wfeed") = um(3)):
    """The RF MIM capacitor: MIM on Metal5 and TopMetal1 over it by Vmim, each
    with its feed, in a ring to the substrate."""
    plate = 0, 0, l, w
    outer, inner = grown(plate, OUT), grown(plate, IN)
    low = grid((w - wfeed) // 2)            # the feeds
    high = low + wfeed
    plus, minus = (-OUT, low, -IN, high), (l + IN, low, l + OUT, high)

    rect(c, "MIM", plate)
    cuts(c, "Vmim", grown(plate, -Mim_d - TV1_d), TV1_a, TV1_b)
    rect(c, "TopMetal1", grown(plate, -Mim_d))
    c.rect("TopMetal1", (-OUT, low), (Mim_d, high))
    rect(c, "Metal5", grown(plate, Mim_c))
    c.rect("Metal5", (l + Mim_c, low), (l + OUT, high))
    rect(c, ("PWell", "block"), grown(plate, um(3)))
    for layer in "Activ", *METALS[:6]:
        rect(c, (layer, "noqrc"), outer)

    # The ring, open where Metal5's feed leaves it.
    x1, y1, x2, y2 = outer
    a1, b1, a2, b2 = inner
    for layer in "Activ", "Metal1":
        c.polygon(layer, [(x1, y1), (x2, y1), (x2, low), (a2, low), (a2, b1), (a1, b1), (a1, b2), (a2, b2),
                          (a2, high), (x2, high), (x2, y2), (x1, y2)])
    ring(c, "pSD", grown(outer, um(0.03)), TIE + 2 * um(0.03))
    bottom = x1, y1, x2, b1
    for side in bottom, (x1, b2, x2, y2), (x1, b1, a1, b2), (a2, b1, x2, low), (a2, high, x2, b2):
        cuts(c, "Cont", grown(side, -OVER))

    for name, layer, box, size, orient in (("PLUS", "TopMetal1", plus, um(0.8), "R90"),
                                           ("MINUS", "Metal5", minus, um(0.8), "R90"),
                                           ("TIE", "Metal1", bottom, um(1), "R0")):
        rect(c, (layer, "pin"), box)
        c.text("TEXT", name, middle(box), size, orient=orient)
    c.text("TEXT", "rfcmim", (l // 2, w + um(2)), um(0.8))
    c.text("TEXT", f"C={capacitance(w, l)}", (l // 2, -um(2)), um(0.8))
