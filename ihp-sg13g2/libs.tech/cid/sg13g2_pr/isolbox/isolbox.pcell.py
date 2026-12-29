from cid.layout import boolean, length, pcell, um
from sg13g2_parts import CONTACT, SURROUND, contacts, grown, rect, ring, sides

NARROW, WIDE = um(1.05), um(1.5)        # the well's ring: 10.8 V, or more
HOLE = um(0.62)                         # NW.b: from NWell to NWell
EDGE = um(0.24)                         # NW.e: NWell round N+ Activ


@pcell
def draw(c, w: length(label="Width", help="w: from outside to outside") = um(3.6),
         l: length(label="Length", help="l: from outside to outside") = um(3.6),
         ring_width: length(label="Ring width (1.05 or 1.5)", help="ring_width: of the N well round it") = NARROW,
         ring_contacts: boolean(label="Ring contacted", help="ring_contacts: contacts and Metal1 all round") = False):
    """The box that keeps a P well from the substrate, l across and w up: a ring of N well,
    its hole's corner at (0, 0), over nBuLay."""
    if ring_width not in (NARROW, WIDE):
        raise ValueError(f"ring_width: {ring_width / 10**6:g} µm is not 1.05 or 1.5 µm")
    hole = 0, 0, l - 2 * ring_width, w - 2 * ring_width
    if min(hole[2:]) < HOLE:
        raise ValueError(f"w, l: its hole would be {hole[2] / 10**6:g} by {hole[3] / 10**6:g} µm, less than 0.62 µm")
    out = grown(hole, ring_width)
    ring(c, "NWell", hole, out)
    ring(c, ("Recog", "diode"), hole, out)
    rect(c, "nBuLay", grown(out, -um(0.4) if ring_width == NARROW else um(0.62) - ring_width))
    activ = grown(hole, EDGE), grown(out, -EDGE)
    ring(c, "Activ", *activ)
    c.label("TEXT", "isolbox", (0, -ring_width // 2))               # what LVS knows it by
    if ring_contacts:
        spare = (ring_width - 2 * EDGE - CONTACT) // 2 - SURROUND   # one column of contacts
        ring(c, "Metal1", grown(activ[0], spare), grown(activ[1], -spare))
        for side in sides(grown(activ[0], spare), grown(activ[1], -spare)):
            contacts(c, grown(side, -SURROUND))
