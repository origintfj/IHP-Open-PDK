"""Guard rings: a strip of contacts around a device, or beside one, to the
substrate or to a well that it is in."""

from itertools import pairwise

from cid.layout import choice, length, um

from .rules import NBL_a, NW_e, Cnt_a, Cnt_b, Cnt_c, pSD_c1
from .shapes import grown, middle, rect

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
    box_ring(c, kind, grown(outer, -WIDTH // 2))


def box_ring(c, kind, box):
    """The same, the box through the middle of its strip."""
    x1, y1, x2, y2 = box
    strip(c, kind, [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)], middle(box))


def strip(c, kind, centreline, name=None):
    """The guard ring along a centreline, across and up; all the way round if
    that ends where it starts, an nwell then filling it. The well's name is at
    name, or, as the substrate's, in the middle of the first segment."""
    segments = list(_segments(centreline))
    for along, (x1, y1, x2, y2), corners in segments:
        into = [Cnt_c if along == "x" or not turns else WIDTH - Cnt_c + Cnt_b for turns in corners]
        if along == "x":
            for x in _contacts(x1 + into[0], x2 - into[1]):
                _contact(c, x, y1 + Cnt_c)
        else:
            for y in _contacts(y1 + into[0], y2 - into[1]):
                _contact(c, x1 + Cnt_c, y)

    def draw(layer, past=0):
        for _, box, _ in segments:
            rect(c, layer, grown(box, past))

    side = middle(segments[0][1])
    draw("Metal1")
    draw("Activ")
    if kind == "nwell":
        past = max((NBL_a - WIDTH) // 2, NW_e)
        draw("NWell", past)
        draw("nBuLay", past)
        if centreline[0] == centreline[-1]:
            c.polygon("NWell", centreline[:-1])
        c.text("NWell", "well", name or side, Cnt_a)
        c.text("TEXT", "well", side, Cnt_a)
    else:
        draw("Substrate", pSD_c1)
        draw("pSD", pSD_c1)
        c.text("Substrate", "sub!", side, Cnt_a)
        c.text("TEXT", "sub!", side, Cnt_a)


def _segments(centreline):
    """Each segment of the strip along a centreline: "x" or "y", the way it
    goes, its box, over the corners it turns at, and whether each end of it,
    the lower first, is such a corner."""
    points = _turns(centreline)
    closed, last = points[0] == points[-1], len(points) - 2
    for i, (p, q) in enumerate(pairwise(points)):
        (p, first), (q, second) = sorted([(p, closed or i > 0), (q, closed or i < last)])
        along = "x" if p[1] == q[1] else "y"
        low, high = (WIDTH // 2 if turns else 0 for turns in (first, second))
        if along == "x":
            box = p[0] - low, p[1] - WIDTH // 2, q[0] + high, q[1] + WIDTH // 2
        else:
            box = p[0] - WIDTH // 2, p[1] - low, q[0] + WIDTH // 2, q[1] + high
        yield along, box, (first, second)


def _turns(centreline):
    """The vertices of a centreline that it turns at, and its ends, the same
    one if it goes all the way round."""
    ways = [(_way(q[0] - p[0]), _way(q[1] - p[1])) for p, q in pairwise(centreline)]
    closed = centreline[0] == centreline[-1]
    points = centreline[:-1] if closed else centreline
    turns = [p for i, p in enumerate(points) if not closed and i in (0, len(ways)) or ways[i - 1] != ways[i]]
    if closed:
        turns.append(turns[0])
    if any(x + u == y + v == 0 for (x, y), (u, v) in pairwise([ways[-1], *ways] if closed else ways)):
        raise ValueError("a guard ring does not go straight back")
    if any(abs(q[0] - p[0]) + abs(q[1] - p[1]) < LEAST - WIDTH for p, q in pairwise(turns)):
        raise ValueError(f"a guard ring goes {(LEAST - WIDTH) / um(1):g} µm or more between its turns and ends")
    return turns


def _way(v):
    return (v > 0) - (v < 0)


def _contacts(low, high):
    """Where each contact of a side starts: as many as fit, from both ends, what
    is left over between the two halves, as in IHP's guard rings."""
    n, pitch = (high - low + Cnt_b) // (Cnt_a + Cnt_b), Cnt_a + Cnt_b
    first = max(n // 2, 1)
    return [low + i * pitch if i < first else high - Cnt_a - (n - 1 - i) * pitch for i in range(n)]


def _contact(c, x, y):
    c.rect("Cont", (x, y), (x + Cnt_a, y + Cnt_a))
