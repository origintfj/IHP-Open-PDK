"""The octagonal inductors, turns of TopMetal2 that cross on TopMetal1: with two
ends, or with a third at the middle of the winding."""

from math import sqrt

from cid.layout import boolean, integer, length, um

from . import rings
from .rules import GRID, METALS, TM2_a, TV2_a, TV2_b, TV2_d
from .shapes import grid, rect, row

DIAGONAL = 1 + sqrt(2)              # an octagon's width over its side
OVER = um(0.01)                     # what is added wherever a diagonal was rounded
FEED = um(30)                       # from the ends' middle to the outer turn
AROUND = um(30)                     # free of fill past the outer turn

WIDTH = length(min=TM2_a, label="Width", help="w")
SPACE = length(min=um(2.1), label="Space", help="s")
DIAMETER = length(min=0, label="Inner diameter", help="d")
UNEXTRACTED = boolean(label="Block parasitic extraction", help="blockqrc")
ETCHED = boolean(label="Substrate etching", help="subE")


def side(across):
    """Half the side of an octagon so wide."""
    return grid(int(across / (2 * DIAGONAL)))


def _slant(across):
    """How much longer half the side of an octagon is, so far further out: by the
    tangent of 22.5 degrees, as IHP rounds it."""
    return grid(across * 4143 // 10000)


def octagon(half, across, y, up=1):
    """The upper half of an octagon around (0, y), from left to right, or going
    down the lower."""
    return [(-across, y + up * half), (-half, y + up * across), (half, y + up * across), (across, y + up * half)]


def inductor(c, name, w, s, d, turns, extracted, etched, ring, distance, middle=False):
    """An inductor of so many turns from the inner diameter d on, its ends at the
    bottom."""
    w, s = 2 * grid(w // 2), 2 * grid(s // 2)
    d = 2 * grid(d // 2)
    beside = grid(int(w / sqrt(2) + s / 2))             # where a crossing starts, from the middle
    cross = beside + _slant(s) + 2 * OVER          # and where it is over
    corner = _slant(w) + OVER                       # half an octagon's side more, outside a turn
    end = cross + s + w
    if turns <= 2:
        end = s + w // 2 if middle else s // 2          # nothing crosses between the ends
    least = _least(w, s, turns, beside)
    if d < least:
        raise ValueError(f"d: {turns} turns of this width and space need at least {least / um(1):g} µm")

    for turn in range(turns):
        y = FEED + (turns - 1 - turn) * (w + s)         # the turn's lower edge
        r = d // 2 + turn * (s + w + OVER)              # its inner edge, from its middle
        half, at, top = side(2 * r), y + w + r, y + w + 2 * r
        for way in 1, -1:
            start = cross if turn else end
            points = [(start, y + w), (half, y + w), (r, at - half), (r, at + half), (half, top), (cross, top),
                      (cross, top + w), (half + corner, top + w), (r + w, at + half + corner),
                      (r + w, at - half - corner), (half + corner, y), (start, y)]
            c.polygon("TopMetal2", [(way * x, py) for x, py in points])
        if turn % 2:
            continue
        # Over to the next turn at the top and to the last one at the bottom, once
        # on each metal.
        if turn < turns - 1:
            step = w + s + 2 * OVER
            _strap(c, "TopMetal1", w, top, step, cross + w, -cross - w, beside, -beside)
            _strap(c, "TopMetal2", w, top, step, -cross, cross, -beside, beside + 3 * OVER)
            _vias(c, cross, top, w)
            _vias(c, -cross - w, top + s + w, w)
        else:
            c.rect("TopMetal2", (-cross, top), (cross, top + w))
        if turn:
            step = w + s
            _strap(c, "TopMetal2", w, y, step, cross, -cross, beside + OVER, -beside)
            _strap(c, "TopMetal1", w, y, step, -cross - w, cross + w + OVER, -beside - OVER, beside)
            _vias(c, cross + OVER, y + step, w)
            _vias(c, -cross - w, y, w)
    if turns % 2 == 0:
        c.rect("TopMetal2", (-cross, FEED), (cross, FEED + w))

    # The ends.
    high = FEED + turns * w + (turns - 1) * s
    metal = "TopMetal2" if turns == 1 else "TopMetal1"
    for text, x in ("LA", -end - w), ("LB", end):
        _end(c, metal, text, x, w, high)
        if turns > 1:
            _vias(c, x, high - w, w)
    if middle:
        _end(c, "TopMetal2", "LC", -w // 2, w, FEED)

    outer = d + 2 * turns * (s + w + OVER)
    c.text("TEXT", name, (0, FEED - w - s + (outer // 2 - side(outer)) // 2 + 2 * side(outer)), w)
    r = outer // 2 - s + AROUND
    half = side(2 * r)
    free = octagon(half, r, r) + octagon(half, r, r, -1)[::-1]
    for layer in (("PWell", "block"), ("Activ", "nofill"), ("GatPoly", "nofill"), *((m, "nofill") for m in METALS),
                  "IND", *(() if extracted else ("NoRCX",)), *(("LBE",) if etched else ())):
        c.polygon(layer, free)
    c.text("TEXT", f"  width={w / um(1):.1f}   space={s / um(1):.1f}   diameter={d / um(1):.2f}   turns={turns}",
           (-r, 2 * turns * w + 2 * (turns - 1) * s + (d // 2 - half) // 2 + 2 * half), um(2), "w")
    rings.around(c, ring, distance)


def _least(w, s, turns, beside):
    """The least inner diameter that the crossings have room in."""
    gap = beside + _slant(s)
    if turns == 1:
        least = (s + 2 * w) * DIAGONAL + 4 * OVER
    elif turns == 2:
        least = (gap + 2 * OVER + w) * 2 * DIAGONAL + OVER
    else:
        least = (2 * gap + 2 * s + 4 * w) * DIAGONAL
    least = grid(int(least))
    return least + least % (2 * GRID)


def _strap(c, layer, w, y, step, start, end, upper, lower):
    """A strap w wide from (start, y) to (end, y + step), its upper edge rising
    from x = upper on, its lower one until x = lower."""
    climb = step if end > start else -step
    c.polygon(layer, [(start, y), (start, y + w), (upper, y + w), (upper + climb, y + w + step), (end, y + w + step),
                      (end, y + step), (lower, y + step), (lower - climb, y)])


def _vias(c, x, y, w):
    """Vias between the top metals in a square of theirs."""
    for i in row(x + TV2_d, x + w - TV2_d, TV2_a, TV2_b):
        for j in row(y + TV2_d, y + w - TV2_d, TV2_a, TV2_b):
            c.rect("TopVia2", (i, j), (i + TV2_a, j + TV2_a))


def _end(c, metal, name, x, w, high):
    c.rect(metal, (x, -um(1)), (x + w, high))
    for layer in metal, "IND":
        c.rect((layer, "pin"), (x, -um(1)), (x + w, um(1)))
    c.text(("IND", "text"), name, (x + w // 2, 0), w // 2)
