"""The poly resistors: a body of GatPoly between two heads, each with a
contact, and several of them side by side."""

from cid.layout import choice, integer, length, um

from .rules import GRID, EXTB_b, Gat_b, M1_c1, M1_e, Cnt_a, Cnt_d, Sal_c, Sal_d, V1_a, V1_b, V1_c, V1_c1, pSD_b
from .shapes import cuts, grid, grown, heat, rect, value

COVER = um(0.18)                        # EXTBlock and the implants past a head

BEND = 2 / 1.85                         # a bend's length for its resistance, in widths, as IHP has it

# The parameters of a resistor that may be several.
SEGMENTS = integer(min=1, label="Number of Segments", help="NumberOfSegments")
CONNECTION = choice("None", "Serial", "Parallel", label="Segment Connection", help="SegmentConnection")
SPACING = length(min=um(0.68), label="Segment Spacing", help="SegmentSpacing, from each to the next")


def segments(c, draw, n, width, connection, spacing, beside=False):
    """n resistors side by side, each so wide, joined in Metal1. draw(x) draws one
    from x and gives the Metal1 of its plus and minus: at opposite ends, or
    beside each other."""
    if n > 1 and spacing < width + Gat_b:
        raise ValueError(f"SegmentSpacing: less than the {(width + Gat_b) / 1e6} µm that each segment needs")
    heads = [draw(i * spacing) for i in range(n)]
    if connection == "Parallel" and beside:
        _joined_beside(c, *zip(*heads))
        return
    for i, (a, b) in enumerate(zip(heads, heads[1:])):
        if connection == "Parallel":
            _join(c, a[0], b[0])
            _join(c, a[1], b[1])
        elif connection == "Serial" and beside:
            _join(c, a[1], b[0])
        elif connection == "Serial":
            _join(c, a[1 - i % 2], b[1 - i % 2])


def _join(c, a, b):
    """Metal1 from one head's to that of another to its right."""
    rect(c, "Metal1", (a[0], max(a[1], b[1]), b[2], min(a[3], b[3])))


def _joined_beside(c, pluses, minuses):
    """The pluses joined, and the minuses, where they are by turns in one row:
    the pluses by Metal1 below it, the minuses by Metal2 over it."""
    top = min(y for _, y, _, _ in pluses + minuses) - M1_e
    bottom = top - Cnt_a - 2 * M1_c1
    c.rect("Metal1", (pluses[0][0], bottom), (pluses[-1][2], top))
    for x1, y1, x2, _ in pluses:
        c.rect("Metal1", (x1, bottom), (x2, y1))
    for minus in minuses:
        cuts(c, "Via1", grown(minus, -V1_c1, -V1_c), V1_a, V1_b)
    c.rect("Metal2", minuses[0][:2], minuses[-1][2:])


def resistance(length, w, bends, ps, *, sheet, wider, ends):
    """In ohms: length is all the stripes', without the bends; sheet is ohms a
    square, wider how much wider the body is than drawn, and ends the ohms of
    each contact for a µm of width."""
    width = w + wider
    return sheet * (length + bends * (BEND * width + ps)) / width + 2 * ends / (w / um(1))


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

    segments(c, draw, n, stripes * (w + ps) - ps, connection, spacing, beside=bends % 2 == 1)
    r = resistance(l * stripes, w, bends, ps, **ohms)
    _text(c, f"{name} r={r:.3f}", w, straight)


def silicided(c, w, l, n, connection, spacing):
    """rsil: n of them, of a stripe each."""
    def draw(x):
        body = x, 0, x + w, l
        for layer in "PolyRes", "RES":
            rect(c, layer, body)
        heat(c, "HeatRes", body, "rsil")
        rect(c, "EXTBlock", grown(body, COVER, 0))
        return [head(c, x, y, up, w, um(0.12), [("EXTBlock", COVER, COVER)]) for y, up in ((0, -1), (l, 1))]

    segments(c, draw, n, w, connection, spacing)
    r = resistance(l, w, 0, 0, sheet=7.0, wider=um(0.01), ends=4.5)
    _text(c, f"rsil r={value(r)}", w, l)


def _text(c, text, w, l):
    """The name and resistance in the middle of the first stripe, along it."""
    c.text("TEXT", text, (w // 2, l // 2), um(0.1), orient="R0" if w > l else "R90")
