"""The MOS capacitors: a gate with contacts above and below, its Activ joined on
both sides to a tap that is around three sides of it."""

from cid.layout import length, um

from .rules import (M1_c1, M1_e, M1_f, Act_b, Cnt_a, Cnt_b1, Cnt_c, Cnt_d, Cnt_e, Cnt_f, NW_c, NW_e, pSD_c, pSD_c1,
                    pSD_i)
from .shapes import contacts, cuts, grown, middle, rect

SIDE = {"min": um(1), "max": um(30)}
WIDTH = length(**SIDE, label="Width", help="w")
LENGTH = length(**SIDE, label="Length", help="l")

TAP = Cnt_a + 2 * Cnt_c                     # the tap's width
IN = Cnt_c - M1_c1                          # its Metal1 to its edge
GATE = Cnt_e + Cnt_a + Cnt_d                # GatPoly past Activ
ACTIV = Cnt_f + Cnt_a + Cnt_c               # Activ past GatPoly


def moscap(c, w, l, p):
    """On NMOS or PMOS Activ, w high. The tap is to the substrate below it, or
    to the NWell and above it."""
    space = M1_f if w >= um(10) else M1_e   # the gate's Metal1 to others
    gate = 0, 0, l, w
    rect(c, "GatPoly", grown(gate, 0, GATE))
    rect(c, "Activ", grown(gate, ACTIV, 0))
    above = Cnt_d - M1_c1, w + Cnt_e - M1_c1, l - Cnt_d + M1_c1, w + Cnt_e + Cnt_a + M1_c1
    below = above[0], w - above[3], above[2], w - above[1]
    for box in above, below:
        contacts(c, box)
    rect(c, ("Metal1", "pin"), below if p else above)

    # The tap: from left to right, beyond the gate from bottom to top, and
    # beside it to the end of its Activ.
    left = -ACTIV - max(Act_b, space - 2 * IN) - TAP
    right = l - left
    if p:
        bottom = w + GATE + space - 2 * IN
        sides = 0, bottom + TAP
    else:
        bottom = -GATE - pSD_i - pSD_c1 - TAP
        sides = bottom, w
    top = bottom + TAP
    beyond = left, bottom, right, top
    tap = [beyond] + [(x, sides[0], x + TAP, sides[1]) for x in (left, right - TAP)]
    for box in tap:
        rect(c, "Activ", box)
        if not p:
            rect(c, "pSD", grown(box, pSD_c1))
    if p:
        rect(c, "pSD", grown(gate, ACTIV + pSD_c, pSD_i))
        c.rect("NWell", (left - NW_e, -2 * NW_c), (right + NW_e, top + NW_e))

    contacts(c, grown(beyond, -IN))
    rect(c, ("Metal1", "pin"), grown(beyond, -IN))
    # The contacts beside the gate, to Activ and to the tap, and the Metal1
    # that joins them.
    first = space - Cnt_e + 2 * M1_c1 + (IN if p else 0)
    low, high = first, w - first
    side = (low, bottom + Cnt_c - Cnt_b1) if p else (top - Cnt_c + Cnt_b1, high)
    for activ, tie in (-Cnt_f - Cnt_a, left + Cnt_c), (l + Cnt_f, right - Cnt_c - Cnt_a):
        cuts(c, "Cont", (activ, low, activ + Cnt_a, high))
        cuts(c, "Cont", (tie, side[0], tie + Cnt_a, side[1]))
        rect(c, "Metal1", (min(activ, tie) - M1_c1, low - M1_c1, max(activ, tie) + Cnt_a + M1_c1, high + M1_c1))
        c.rect("Metal1", (tie - M1_c1, min(low - M1_c1, bottom + IN)), (tie + Cnt_a + M1_c1, max(high + M1_c1, top - IN)))
    c.text("TEXT", "moscap_p" if p else "moscap_n", middle(gate), um(0.1))
