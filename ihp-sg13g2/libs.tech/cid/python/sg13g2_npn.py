"""The layout of the NPN transistors whose emitters' length may be chosen,
shared by the parametric cells of sg13g2_pr: npn13G2l and npn13G2v.

  draw(c, nx, le, kind)

kind, L or V, is a transistor's dimensions across, each from the middle
of its emitter and the same on both sides; up, they are from the ends of
its emitter.
"""

from collections import namedtuple

from cid.layout import integer, length, um
from sg13g2_parts import CONTACT, CONTACT_SPACE, grown, guard, rect

FOOT = um(3.1)                          # where the emitters start, up
PAST = um(0.28)                         # Activ and Metal1 past an emitter's ends
CONTACTS = um(0.21)                     # square contacts' first, from the emitter's start
VIA, VIA_SPACE = um(0.19), um(0.22)     # V1.a, V1.b
VIA_EDGE = um(0.05)                     # V1.c1

Kind = namedtuple("Kind", [
    "name",                             # what DRC knows it by, in a label
    "window", "wide",                   # the emitter's layer, and half its width
    "middle", "pitch",                  # the first emitter's, and from one to the next
    "activ",                            # where the collector's Activ ends
    "mask",                             # Activ.mask, instead of Activ, from and to
    "collector", "base",                # their Metal1, from and to
    "emitter",                          # its Metal1's end, and that past the emitter's ends
    "metal",                            # Metal2 past the emitter's ends
    "squares",                          # where the columns of square contacts start
    "bars", "bar",                      # and contacts as long as the emitter, and past its ends
    "via",                              # Via1 as one bar, past the emitter's ends; None: squares
    "trans"])                           # where TRANS ends
L = Kind("npn13G2L", "EmWind", um(0.035), um(3.9), um(2.8), um(1.4), um((0.13, 0.74)), um((1.01, 1.4)),
         um((0.355, 0.515)), um((0.13, 0.2)), um(0.2), um((-0.515, 0.355)), um((-1.22, -0.08, 1.06)), um(0.15),
         um(0.1), um(3))
V = Kind("npn13G2V", "EmWiHV", um(0.06), um(3.87), um(2.34), um(1.17), um((0.13, 0.765)), um((0.85, 1.17)),
         um((0.355, 0.525)), um((0.13, 0.28)), um(0.28), um((-1.07, -0.52, 0.36, 0.91)), um((-0.08,)), um(0.06), None,
         um(2.97))


def emitters(most):
    return integer(min=1, max=most, label="Emitters", help="nx")


def emitter_length(most):
    return length(min=um(1), max=most, label="Emitter length", help="le")


def draw(c, nx, le, kind):
    end = FOOT + le
    foot, head = FOOT - PAST, end + PAST

    def both(layer, middle, span, y1, y2):
        """The same on both sides of an emitter."""
        for a, b in (span, (-span[1], -span[0])):
            rect(c, layer, (middle + a, y1, middle + b, y2))

    for x in (kind.middle + i * kind.pitch for i in range(nx)):
        window = x - kind.wide, FOOT, x + kind.wide, end
        rect(c, kind.window, window)
        rect(c, "HeatTrans", grown(window, um(0.05)))
        rect(c, "Activ", (x - kind.mask[0], foot, x + kind.mask[0], head))
        both(("Activ", "mask"), x, kind.mask, foot, head)
        both("Activ", x, (kind.mask[1], kind.activ), foot, head)

        # Metal1 joins the collectors past the emitters' ends, and the bases before them.
        both("Metal1", x, kind.collector, foot, end + um(1))
        both("Metal1", x, kind.base, um(2.1), head)
        wide, past = kind.emitter
        rect(c, "Metal1", (x - wide, FOOT - past, x + wide, end + past))
        for a in kind.bars:
            rect(c, "Cont", (x + a, FOOT - kind.bar, x + a + CONTACT, end + kind.bar))
        for a in kind.squares:
            for y in range(FOOT - CONTACTS, end + CONTACTS - CONTACT + 1, CONTACT + CONTACT_SPACE):
                rect(c, "Cont", (x + a, y, x + a + CONTACT, y + CONTACT))
        if kind.via is not None:
            rect(c, "Via1", (x - VIA // 2, FOOT - kind.via, x + VIA // 2, end + kind.via))
        else:
            for y in range(foot + VIA_EDGE, head - VIA_EDGE - VIA + 1, VIA + VIA_SPACE):
                rect(c, "Via1", (x - VIA // 2, y, x + VIA // 2, y + VIA))

    first, last = kind.middle, kind.middle + (nx - 1) * kind.pitch
    out = kind.collector[1]
    rect(c, "Metal1", (first - out, end + um(1), last + out, end + um(1.65)))
    rect(c, "Metal1", (first - kind.base[1], um(1.45), last + kind.base[1], um(2.1)))
    rect(c, "Metal2", (first - out, FOOT - kind.metal, last + out, end + kind.metal))
    trans = first - kind.trans, um(0.9), last + kind.trans, end + um(2.2)
    rect(c, "TRANS", trans)
    c.label("TEXT", kind.name, (kind.middle, FOOT))
    guard(c, grown(trans, um(0.2)), um(0.5), um(0.2))
