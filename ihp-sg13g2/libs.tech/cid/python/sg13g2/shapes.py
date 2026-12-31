"""Rows of cuts, and the other shapes that the devices are made of. A box is
(x1, y1, x2, y2)."""

from cid.layout import um

from .rules import GRID, M1_c1, Cnt_a, Cnt_b, Cnt_b1, Cnt_b1_nr, Cnt_c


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
    """The middle of the box, for a text: to 1 nm, as GDS has it."""
    x1, y1, x2, y2 = box
    return tuple((a + b) // 2 // um(0.001) * um(0.001) for a, b in ((x1, x2), (y1, y2)))


def rect(c, layer, box):
    c.rect(layer, box[:2], box[2:])


def spread(low, high, size, space):
    """Where each of as many cuts starts as fit from low to high, evenly
    spread from end to end, as in most of IHP's devices; one alone is in the
    middle."""
    n = (high - low + space) // (size + space)
    if n == 1:
        return [grid((low + high - size) // 2)]
    return [grid(low + i * (high - low - size) // (n - 1)) for i in range(n)]


def row(low, high, size, space):
    """Where each of as many cuts starts as fit from low to high, just space
    apart and in the middle, as in IHP's capacitors, inductors and vias."""
    n = (high - low + space) // (size + space)
    first = low + (high - low - n * (size + space) + space) // 2
    return [grid(first + i * (size + space)) for i in range(n)]


def cuts(c, layer, box, size=Cnt_a, space=Cnt_b):
    """Rows and columns of cuts, spread in the box to its edges."""
    x1, y1, x2, y2 = box
    for x in spread(x1, x2, size, space):
        for y in spread(y1, y2, size, space):
            c.rect(layer, (x, y), (x + size, y + size))


def contacts(c, box, beside=M1_c1, up=None):
    """Metal1 and the contacts in it, so far in from its edges, or this far
    across and so far up and down."""
    rect(c, "Metal1", box)
    cuts(c, "Cont", grown(box, -beside, None if up is None else -up))


def array(c, box):
    """As many contacts as fit on Activ, in its middle, and the box they fill:
    further apart both ways when many, as in IHP's taps and antenna diodes."""
    x1, y1, x2, y2 = grown(box, -Cnt_c)
    space = Cnt_b
    if min(len(row(x1, x2, Cnt_a, space)), len(row(y1, y2, Cnt_a, space))) >= Cnt_b1_nr:
        space = Cnt_b1
    xs, ys = row(x1, x2, Cnt_a, space), row(y1, y2, Cnt_a, space)
    for x in xs:
        for y in ys:
            c.rect("Cont", (x, y), (x + Cnt_a, y + Cnt_a))
    return xs[0], ys[0], xs[-1] + Cnt_a, ys[-1] + Cnt_a


def ring(c, layer, outer, width):
    """A ring, its outer edge the box."""
    between(c, layer, *([(x1, y1), (x2, y1), (x2, y2), (x1, y2)] for x1, y1, x2, y2 in (outer, grown(outer, -width))))


def between(c, layer, outside, inside):
    """What is between two outlines, joined where they start."""
    c.polygon(layer, [*outside, outside[0], inside[0], *inside[::-1]])


def heat(c, layer, box, device):
    """Where a device gives off heat, HeatTrans or HeatRes, and its name there."""
    rect(c, layer, box)
    c.text(layer, device, middle(box), um(0.001))


def value(v):
    """v with three figures and a letter for its power of ten: 74.8f."""
    for power, letter in zip(range(9, -19, -3), "GMk munpf"):
        if abs(v) >= 10 ** power:
            return f"{v / 10 ** power:.3g}{letter}".replace(" ", "")
    return "0"
