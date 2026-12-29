"""The poly resistors' layout, shared by the parametric cells of sg13g2_pr:
rsil, rppd and rhigh.

  draw(c, w, l, b, ps, gap, metal_end)          what all three have; its boxes
  high_ohmic(c, w, l, b, ps, metal_end, implants)   rppd, rhigh: with no silicide

and their parameters' kinds: WIDTH, stripe(least), BENDS and SPACE.

The body, marked PolyRes, is b + 1 stripes up the page, side by side, of l
each on average, joined at top and bottom by turns, from (0, 0) at the
first one's end. With more than one bend the ends go past the bends, for
their contacts to be clear of them, and the stripes between are the
shorter for it: the body is as long as the model takes it to be.
"""

from cid.layout import integer, length, um
from sg13g2_parts import CONTACT, SURROUND, around, grown, rect

# IHP's rules (SG13G2_os_layout_rules.pdf), by its names for them.
SPACED = um(0.18)                       # Rsil.e, Rppd.b, Rhi.c: EXTBlock, pSD, nSD round GatPoly
UNSILICIDED = um(0.2)                   # Sal.c, Sal.e: SalBlock past GatPoly, to a contact
METAL_SIDE = um(0.05)                   # M1.c1: Metal1 past a contact, across

WIDTH = length(min=um(0.5), label="Width", help="w: of each stripe")
BENDS = integer(min=0, label="Bends", help="b: one fewer than the stripes")
SPACE = length(min=um(0.18), label="Stripe spacing", help="ps")


def stripe(least):
    return length(min=least, label="Stripe length", help="l: of each stripe, on average")


def draw(c, w, l, b, ps, gap, metal_end):
    """The body and its ends, their contacts gap from it: (the body's
    stripes, the box round it all)."""
    grid = c.technology["grid"]
    n = b + 1
    past = w + UNSILICIDED if b > 1 else 0
    straight = (n * l - 2 * past) // (n * grid) * grid
    rest = n * (l - straight) - 2 * past                # to the grid: the last one's
    if straight < ps:
        raise ValueError(f"l: stripes of {l / 10**6:g} µm are too short for {b} bends {w / 10**6:g} µm wide")
    low, high = past, past + straight
    starts = [i * (w + ps) for i in range(n)]
    stripes = [[x, low, x + w, high] for x in starts]
    bends = [(x, low - w, x + 2 * w + ps, low) if i % 2 else (x, high, x + 2 * w + ps, high + w)
             for i, x in enumerate(starts[:-1])]
    stripes[0][1] = 0
    if b % 2:
        stripes[-1][1] = -rest
    else:
        stripes[-1][3] = high + past + rest
    for box in stripes + bends:
        rect(c, "PolyRes", box)
        rect(c, "HeatRes", box)

    def end(x, y, up):
        """The poly of an end at (x, y), up or down from it, contacted."""
        def out(a, b):
            return (x, y + a, x + w, y + b) if up else (x, y - b, x + w, y - a)
        bar = grown(out(gap, gap + CONTACT), -SURROUND, 0)
        rect(c, "Cont", bar)
        rect(c, "Metal1", grown(bar, METAL_SIDE, metal_end))
        poly = out(0, gap + CONTACT + SURROUND)
        rect(c, "GatPoly", poly)
        return poly

    ends = [end(0, 0, False), end(starts[-1], stripes[-1][1 if b % 2 else 3], not b % 2)]
    whole = around(stripes + bends + ends)
    rect(c, "EXTBlock", grown(whole, SPACED))
    return stripes, whole


def high_ohmic(c, w, l, b, ps, metal_end, implants):
    """A resistor without silicide, of these implants."""
    stripes, whole = draw(c, w, l, b, ps, UNSILICIDED, metal_end)
    for layer in implants:
        rect(c, layer, grown(whole, SPACED))
    # Round the bends as well; the ends' contacts are outside it.
    first, last = stripes[0], stripes[-1]
    box = first[0], 0, last[2], first[3] + (w + UNSILICIDED if b else 0)
    for layer in ("SalBlock", "EXTBlock"):
        rect(c, layer, grown(box, UNSILICIDED, 0))
        rect(c, layer, grown(last, UNSILICIDED, 0))
