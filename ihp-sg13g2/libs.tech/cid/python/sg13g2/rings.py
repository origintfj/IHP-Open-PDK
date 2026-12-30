"""Guard rings: a ring of contacts around a device, to the substrate or to a
well that it is in."""

from cid.layout import choice, length, um

from .rules import NBL_a, NW_e, Cnt_a, Cnt_b, Cnt_c, pSD_c1
from .shapes import grown, middle, rect, ring

WIDTH = Cnt_a + 2 * Cnt_c
LEAST = 2 * (WIDTH - Cnt_c + Cnt_b) + Cnt_a         # a side with a contact between its corners'

# The parameters of a device that may have one around it.
NWELL = choice("none", "nwell", label="Guard Ring Type", help="guardRingType")
PSUB = choice("none", "psub", label="Guard Ring Type", help="guardRingType")
EITHER = choice("none", "nwell", "psub", label="Guard Ring Type", help="guardRingType")
DISTANCE = length(min=um(0.6), label="Guard Ring Distance", help="guardRingDistance")


def around(c, kind, distance):
    """A guard ring around all that is in the cell, so far from it."""
    if kind != "none":
        guard_ring(c, kind, grown(c.box, distance))


def guard_ring(c, kind, outer):
    """A guard ring to an nwell or psub, the outer edge of its Activ the box."""
    x1, y1, x2, y2 = outer
    left, bottom, right, top = grown(outer, -WIDTH)
    for y in y1, top:
        c.rect("Metal1", (x1, y), (x2, y + WIDTH))
    for x in x1, right:
        c.rect("Metal1", (x, bottom), (x + WIDTH, top))
    for along in _contacts(x1 + Cnt_c, x2 - Cnt_c):
        for y in y1, top:
            _contact(c, along, y + Cnt_c)
    for along in _contacts(bottom - Cnt_c + Cnt_b, top + Cnt_c - Cnt_b):
        for x in x1, right:
            _contact(c, x + Cnt_c, along)

    side = middle((x1, y1, x2, bottom))             # where its name goes
    ring(c, "Activ", outer, WIDTH)
    if kind == "nwell":
        past = max((NBL_a - WIDTH) // 2, NW_e)
        rect(c, "NWell", grown(outer, past))
        ring(c, "nBuLay", grown(outer, past), NBL_a)
        c.label("NWell", "well", middle(outer))
        c.label("TEXT", "well", side)
    else:
        for layer in "Substrate", "pSD":
            ring(c, layer, grown(outer, pSD_c1), WIDTH + 2 * pSD_c1)
        c.label("Substrate", "sub!", side)
        c.label("TEXT", "sub!", side)


def _contacts(low, high):
    """Where each contact of a side starts: as many as fit, from both ends, what
    is left over between the two halves."""
    n, pitch = (high - low + Cnt_b) // (Cnt_a + Cnt_b), Cnt_a + Cnt_b
    first = max(n // 2, 1)
    return [low + i * pitch if i < first else high - Cnt_a - (n - 1 - i) * pitch for i in range(n)]


def _contact(c, x, y):
    c.rect("Cont", (x, y), (x + Cnt_a, y + Cnt_a))
