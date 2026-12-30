"""The poly resistors: a body of GatPoly between two heads, each with a
contact, and several of them side by side."""

from cid.layout import choice, integer, length, um

from .rules import GRID, EXTB_b, M1_c1, Cnt_a, Cnt_d, Sal_c, Sal_d, pSD_b
from .shapes import grid, grown, heat, rect, value

COVER = um(0.18)                        # EXTBlock and the implants past a head

# The parameters of a resistor that may be several.
SEGMENTS = integer(min=1, label="Number of Segments", help="NumberOfSegments")
CONNECTION = choice("None", "Serial", "Parallel", label="Segment Connection", help="SegmentConnection")
SPACING = length(min=um(0.68), label="Segment Spacing", help="SegmentSpacing, from each to the next")


def segments(c, draw, n, connection, spacing):
    """n resistors side by side, joined in Metal1. draw(x) draws one from x and
    gives the Metal1 of its plus and minus."""
    before = draw(0)
    for i in range(1, n):
        heads = draw(i * spacing)
        for which, (a, b) in enumerate(zip(before, heads)):     # plus, minus
            if connection == "Parallel" or connection == "Serial" and i % 2 == which:
                rect(c, "Metal1", (a[0], a[1], b[2], b[3]))
        before = heads


def resistance(length, w, bends, ps, *, sheet, wider, ends):
    """In ohms: length is all the stripes', without the bends; sheet is ohms a
    square, wider how much wider the body is than drawn, and ends the ohms of
    each contact for a µm of width."""
    width = w + wider
    return sheet * (length + bends * (2 / 1.85 * width + ps)) / width + 2 * ends / (w / um(1))


def head(c, x, y, up, w, contact, cover, metal=M1_c1):
    """The end of a body w wide from x, up from y or down from it (up 1 or -1):
    its contact so far from the body, cover the layers past it, each with how
    far to the left and right, metal how far Metal1 is past the contact to the
    body and away from it. Gives its Metal1."""
    def box(low, high, left, right):
        a, b = sorted((y + up * low, y + up * high))
        return x - left, a, x + w + right, b

    end = contact + Cnt_a + Cnt_d
    rect(c, "GatPoly", box(0, end, 0, 0))
    rect(c, "Cont", box(contact, contact + Cnt_a, -Cnt_d, -Cnt_d))
    plate = box(contact - metal, contact + Cnt_a + metal, M1_c1 - Cnt_d, M1_c1 - Cnt_d)
    rect(c, "Metal1", plate)
    rect(c, ("Metal1", "pin"), plate)
    for layer, left, right in cover:
        rect(c, layer, box(-COVER, end + COVER, left, right))
    return plate


def resistor(c, name, w, l, bends, ps, n, connection, spacing, *, implants, inside=0, metal, **ohms):
    """The device IHP calls name, its silicide blocked: n of them, each of
    bends + 1 stripes l long and ps apart. inside is how far the implants stay
    in from the bends that are away from the heads, metal is as head has it, and
    ohms as resistance has them."""
    stripes = bends + 1
    # Where the bends would be too close to the heads, the first and the last
    # stripe are longer by push, and all are shorter for it; what the grid
    # leaves is put back at the end of the last.
    push = w + Sal_c if ps < Sal_c + Sal_d and stripes > 2 else 0
    less = grid(2 * push // stripes) + GRID if push else 0
    rest = less * stripes - 2 * push
    straight = l - less
    if straight <= 0:
        raise ValueError(f"l: too short for {bends} bends {ps / 1e6} µm apart")
    blocks = [("SalBlock", Sal_c), ("EXTBlock", Sal_c), *((layer, COVER) for layer in implants)]

    def draw(x):
        def left(i):
            return x + i * (w + ps)

        def body(box):
            rect(c, "PolyRes", box)
            heat(c, "HeatRes", box, name)

        def cover(first, last, low, high, up=0, down=0, inside=0):
            """The blocks over these stripes, and past them at the top or bottom."""
            for layer, by in blocks:
                bottom = low + (inside if layer in implants else 0)
                rect(c, layer, (left(first) - by, bottom - down * by, left(last) + w + by, high + up * by))

        # The stripes and bends, from 0 up to top; low and high are the bends'.
        low, high = push, push + straight
        for i in range(stripes):
            y1, y2 = low, high
            if i == 0:
                y1 = 0
            if i == bends:
                y1, y2 = (y1, y2 + push + rest) if i % 2 == 0 else (y1 - push - rest, y2)
            body((left(i), y1, left(i) + w, y2))
            if i < bends:
                y = high if i % 2 == 0 else low - w
                body((left(i), y, left(i + 1) + w, y + w))
        end, up = (y2, 1) if bends % 2 == 0 else (y1, -1)

        if push:
            cover(0, bends, 0, high + w, up=1, inside=inside)
            cover(bends, bends, *sorted((end, end - up * rest)))
        else:
            cover(0, bends, 0, l)
            if bends > 0:
                cover(0, bends - stripes % 2, l, l + w, up=1)
            if bends > 1:
                cover(1, bends - bends % 2, -w, 0, down=1)

        # What covers a head goes on to the next stripe's bend if the gap is small.
        def reach(space, by):
            gap = ps - COVER - by
            return ps - by if not push and 0 < gap < space else COVER

        toward = [("EXTBlock", reach(EXTB_b, Sal_c)), *((layer, reach(pSD_b, COVER)) for layer in implants)]
        plus = head(c, x, 0, -1, w, Sal_c, [(layer, COVER, by if bends else COVER) for layer, by in toward], metal)
        minus = head(c, left(bends), end, up, w, Sal_c,
                     [(layer, by if bends > 1 else COVER, COVER) for layer, by in toward], metal)
        return plus, minus

    segments(c, draw, n, connection, spacing)
    r = resistance(l * stripes, w, bends, ps, **ohms)
    c.label("TEXT", f"{name} r={r:.3f}", (w // 2, straight // 2))


def silicided(c, w, l, n, connection, spacing):
    """rsil: n of them, of a stripe each."""
    def draw(x):
        body = x, 0, x + w, l
        for layer in "PolyRes", "RES":
            rect(c, layer, body)
        heat(c, "HeatRes", body, "rsil")
        rect(c, "EXTBlock", grown(body, COVER, 0))
        return [head(c, x, y, up, w, um(0.12), [("EXTBlock", COVER, COVER)]) for y, up in ((0, -1), (l, 1))]

    segments(c, draw, n, connection, spacing)
    r = resistance(l, w, 0, 0, sheet=7.0, wider=um(0.01), ends=4.5)
    c.label("TEXT", f"rsil r={value(r)}", (w // 2, l // 2))
