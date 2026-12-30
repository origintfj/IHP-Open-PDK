"""Rows of cuts, and the other shapes that the devices are made of. A box is
(x1, y1, x2, y2)."""

from .rules import GRID, Cnt_a, Cnt_b


def grid(v):
    """v, on the grid: down to it."""
    return v // GRID * GRID


def grown(box, by, up=None):
    """The box, larger by this much on every side, or this much across and so
    much up and down."""
    x1, y1, x2, y2 = box
    up = by if up is None else up
    return x1 - by, y1 - up, x2 + by, y2 + up


def middle(box):
    x1, y1, x2, y2 = box
    return (x1 + x2) // 2, (y1 + y2) // 2


def rect(c, layer, box):
    c.rect(layer, box[:2], box[2:])


def spread(low, high, size, space):
    """Where each of as many cuts starts as fit from low to high, evenly
    spread from end to end; one alone is in the middle."""
    n = (high - low + space) // (size + space)
    if n == 1:
        return [grid((low + high - size) // 2)]
    return [grid(low + i * (high - low - size) // (n - 1)) for i in range(n)]


def cuts(c, layer, box, size=Cnt_a, space=Cnt_b):
    """Rows and columns of cuts, spread in the box to its edges."""
    x1, y1, x2, y2 = box
    for x in spread(x1, x2, size, space):
        for y in spread(y1, y2, size, space):
            c.rect(layer, (x, y), (x + size, y + size))


def ring(c, layer, outer, width):
    """A ring, its outer edge the box."""
    x1, y1, x2, y2 = outer
    a1, b1, a2, b2 = grown(outer, -width)
    c.polygon(layer, [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, b2), (a1, b2), (a2, b2), (a2, b1), (a1, b1),
                      (a1, b2), (x1, b2)])


def heat(c, layer, box, device):
    """Where a device gives off heat, HeatTrans or HeatRes, and its name there."""
    rect(c, layer, box)
    c.label(layer, device, middle(box))
