"""What the devices of sg13g2_pr are drawn from: IHP's rules that several
need, and shapes made of others.

A box is (x1, y1, x2, y2).

  grown(box, by, up)            it, larger by `by` at its sides and `up` (by) at its ends
  around(boxes)                 the smallest round them all
  rect(c, layer, box)
  sides(inner, outer)           the frame between two: its left, right, bottom and top
  ring(c, layer, inner, outer)  that frame
  contacts(c, box)              as many as fit in it, in its middle
  diffusion(c, w, l)            Activ from (0, 0), covered with contacts
  guard(c, box, width, past)    a P+ ring round it, to be the substrate's contact,
                                pSD past its Activ
"""

from cid.layout import um

# IHP's rules (SG13G2_os_layout_rules.pdf), by its names for them.
CONTACT = um(0.16)                      # Cnt.a, CntB.a
CONTACT_SPACE = um(0.18)                # Cnt.b
CONTACT_SPACE_LARGE = um(0.2)           # Cnt.b1: in an array of more than 4 rows and columns
SURROUND = um(0.07)                     # Cnt.c, Cnt.d: Activ, GatPoly round a contact
CONTACT_GATE = um(0.11)                 # Cnt.f: a diffusion's contact to a gate
CONTACT_ACTIV = um(0.14)                # Cnt.e: a gate's contact to Activ
METAL_SPACE = um(0.18)                  # M1.b
METAL_END = um(0.05)                    # M1.c1: Metal1 past a contact, on two sides
IMPLANT = um(0.18)                      # pSD.c: pSD round P+ Activ
TAP_IMPLANT = um(0.03)                  # pSD.c1: the same of a substrate contact
WELL = um(0.31)                         # NW.c: NWell round P+ Activ
WELL_TAP = um(0.24)                     # NW.e: NWell round N+ Activ


def grown(box, by, up=None):
    up = by if up is None else up
    x1, y1, x2, y2 = box
    return x1 - by, y1 - up, x2 + by, y2 + up


def around(boxes):
    x1, y1, x2, y2 = zip(*boxes)
    return min(x1), min(y1), max(x2), max(y2)


def rect(c, layer, box):
    c.rect(layer, box[:2], box[2:])


def sides(inner, outer):
    x1, y1, x2, y2 = inner
    left, bottom, right, top = outer
    return (left, y1, x1, y2), (x2, y1, right, y2), (left, bottom, right, y1), (left, y2, right, top)


def ring(c, layer, inner, outer):
    for side in sides(inner, outer):
        rect(c, layer, side)


def contacts(c, box):
    grid = c.technology["grid"]
    x1, y1, x2, y2 = box

    def fit(length, space):
        return (length + space) // (CONTACT + space)

    large = min(fit(x2 - x1, CONTACT_SPACE), fit(y2 - y1, CONTACT_SPACE)) > 4
    space = CONTACT_SPACE_LARGE if large else CONTACT_SPACE

    def starts(a, b):
        n = fit(b - a, space)
        first = a + (b - a - (n * (CONTACT + space) - space)) // 2 // grid * grid
        return [first + i * (CONTACT + space) for i in range(n)]

    for x in starts(x1, x2):
        for y in starts(y1, y2):
            c.rect("Cont", (x, y), (x + CONTACT, y + CONTACT))


def diffusion(c, w, l):
    rect(c, "Activ", (0, 0, w, l))
    inside = grown((0, 0, w, l), -CONTACT_ACTIV)
    contacts(c, inside)
    rect(c, "Metal1", grown(inside, 0, METAL_END))


def guard(c, box, width, past):
    ring(c, "Activ", box, grown(box, width))
    ring(c, "pSD", grown(box, -past), grown(box, width + past))
