"""The npn transistors: what is around them all, and npn13G2L and npn13G2V,
whose emitters are upright with a base and a collector contact on each side."""

from typing import NamedTuple

from cid.layout import um

from .rules import Cnt_a, Cnt_b, V1_a, V1_b
from .shapes import grown, middle, rect, ring

PSD, TIE = um(0.9), um(0.5)                 # the width of the ring of pSD, and of the Activ in it
IN = um(0.2)                                # which is so far in
HEAT = um(0.05)                             # HeatTrans past the emitter


def substrate(c, outer):
    """The substrate tie around the transistors, its pSD's outer edge the box,
    and TRANS in it."""
    ring(c, "pSD", outer, PSD)
    ring(c, "Activ", grown(outer, -IN), TIE)
    rect(c, "TRANS", grown(outer, -PSD))


def pin(c, metal, name, box):
    rect(c, (metal, "pin"), box)
    c.text("TEXT", name, middle(box), min(box[2] - box[0], box[3] - box[1]) // 2)


class Kind(NamedTuple):
    """A transistor's layers and sizes, across it from its middle."""
    name: str
    emitter: str                            # the emitter window's layer
    half: int                               # and half its width
    base: tuple                             # the base's Metal1, from and to
    collector: tuple                        # and the collector's, to the transistor's edge
    mask: int                               # where the Activ mask beside the emitter ends
    metal: int                              # the emitter's metals past its window, up and down
    first: int                              # the middle of the first one, from the pSD's edge


L = Kind("npn13G2L", "EmWind", um(0.035), (um(0.355), um(0.515)), (um(1.01), um(1.4)), um(0.74), um(0.2), um(3.9))
V = Kind("npn13G2V", "EmWiHV", um(0.06), (um(0.355), um(0.525)), (um(0.85), um(1.17)), um(0.765), um(0.28), um(3.87))

EMITTER = um(0.13)                          # half the emitter's Metal1, and its Activ
LOW = um(3.1)                               # the emitters' lower ends
ACTIV = um(0.28)                            # Activ past them
BAR = um(0.65)                              # the height of what joins the bases, and the collectors


def npn(c, kind, le, nx):
    """nx transistors side by side, and their middles across."""
    edge = kind.collector[1]
    step = 2 * edge
    xs = [kind.first + i * step for i in range(nx)]
    left, right = xs[0], xs[-1]
    high = LOW + le
    low_a, high_a = LOW - ACTIV, high + ACTIV
    base, collector = low_a - um(0.72), high_a + um(0.72)
    for x in xs:
        window = x - kind.half, LOW, x + kind.half, high
        rect(c, kind.emitter, window)
        rect(c, "HeatTrans", grown(window, HEAT))
        c.rect("Activ", (x - EMITTER, low_a), (x + EMITTER, high_a))
        c.rect("Metal1", (x - EMITTER, LOW - kind.metal), (x + EMITTER, high + kind.metal))
        for side in -1, 1:
            def strip(layer, span, low, high):
                c.rect(layer, (x + side * span[0], low), (x + side * span[1], high))
            strip(("Activ", "mask"), (EMITTER, kind.mask), low_a, high_a)
            strip("Activ", (kind.mask, edge), low_a, high_a)
            strip("Metal1", kind.base, base, high_a)
            strip("Metal1", kind.collector, low_a, collector)
    bases = left - kind.base[1], base - BAR, right + kind.base[1], base
    collectors = left - edge, collector, right + edge, collector + BAR
    emitters = left - edge, LOW - kind.metal, right + edge, high + kind.metal
    for metal, name, box in ("Metal1", "B", bases), ("Metal1", "C", collectors), ("Metal2", "E", emitters):
        rect(c, metal, box)
        pin(c, metal, name, box)
    substrate(c, (0, 0, right + kind.first, high + um(3.1)))
    c.text("HeatTrans", kind.name, (left, (LOW + high) // 2), um(0.001))
    c.text("TEXT", kind.name, (um(1.75), um(1)), um(0.35), "sw")
    return xs


def contacts(c, x, le):
    """A column of contacts beside an emitter, x their middle."""
    column(c, "Cont", x, LOW - um(0.21), LOW + le + um(0.16), Cnt_a, Cnt_b)


def vias(c, x, le):
    """A column of Via1 on an emitter."""
    column(c, "Via1", x, LOW - um(0.23), LOW + le + um(0.27), V1_a, V1_b)


def column(c, layer, x, low, high, size, space):
    """As many cuts as fit from low to high, from low up, as in IHP's
    bipolars."""
    for y in range(low, high - size + 1, size + space):
        c.rect(layer, (x - size // 2, y), (x - size // 2 + size, y + size))


def bar(c, layer, x, width, le, past):
    """A cut as long as the emitter and more."""
    c.rect(layer, (x - width // 2, LOW - past), (x - width // 2 + width, LOW + le + past))
