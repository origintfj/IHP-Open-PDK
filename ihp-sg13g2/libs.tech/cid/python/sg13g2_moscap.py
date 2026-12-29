"""The layout of the MOS capacitors, shared by the parametric cells of
sg13g2_pr: sg13_moscap_n and sg13_moscap_p.

  draw(c, w, l, pmos)

The gate, l across and w up from (0, 0), is one plate, contacted at both
ends. The diffusion at its sides is joined in Metal1 to the substrate's
or well's contact round three sides of it: the other plate.
"""

from cid.layout import length, um
from sg13g2_parts import (CONTACT, CONTACT_ACTIV, CONTACT_GATE, CONTACT_SPACE, IMPLANT, METAL_END, SURROUND,
                          TAP_IMPLANT, WELL_TAP, contacts, grown, rect)

SIDE = CONTACT_GATE + CONTACT + SURROUND        # the diffusion past the gate
GATE_END = CONTACT_ACTIV + CONTACT + SURROUND   # the gate past the diffusion
TAP = um(0.3)                           # the contact's width
TAP_SPACE = um(0.21)                    # Act.b: from the diffusion
METAL = um(0.02)                        # Metal1 inside the contact's Activ
CORNER = CONTACT_SPACE - SURROUND       # the sides' contacts from the bar

WIDTH = length(min=um(1), max=um(30), label="Width", help="w")
LENGTH = length(min=um(1), max=um(30), label="Length", help="l")


def draw(c, w, l, pmos):
    core = 0, 0, l, w
    rect(c, "GatPoly", grown(core, 0, GATE_END))
    rect(c, "Activ", grown(core, SIDE, 0))
    c.label("TEXT", "moscap_p" if pmos else "moscap_n", (l // 2, w // 2))    # what LVS knows it by
    for y in (-CONTACT_ACTIV - CONTACT, w + CONTACT_ACTIV):
        end = SURROUND, y, l - SURROUND, y + CONTACT
        contacts(c, end)
        rect(c, "Metal1", grown(end, METAL_END))

    # The contact of the substrate, under the gate, or of the well, over it: up
    # the sides, and across, the bar.
    left, right = -SIDE - TAP_SPACE - TAP, l + SIDE + TAP_SPACE + TAP
    if pmos:
        inset = um(0.2)                 # the contacts' beside the gate, from its ends
        edge = w + GATE_END + IMPLANT
        bar = left, edge, right, edge + TAP
        sides = [(left, 0, left + TAP, edge), (right - TAP, 0, right, edge)]
        columns = inset, edge - CORNER
        metal = inset - METAL_END, edge + SURROUND
        rect(c, "pSD", grown(core, SIDE + IMPLANT, um(0.3)))                    # pSD.i
        rect(c, "NWell", (left - WELL_TAP, -um(0.62), right + WELL_TAP, bar[3] + WELL_TAP))
    else:
        inset = um(0.18)
        edge = -GATE_END - um(0.33)
        bar = left, edge - TAP, right, edge
        sides = [(left, edge, left + TAP, w), (right - TAP, edge, right, w)]
        columns = edge + CORNER, w - inset
        metal = edge - SURROUND, w - inset + METAL_END
        for tap in (bar, *sides):
            rect(c, "pSD", grown(tap, TAP_IMPLANT))
    for tap in (bar, *sides):
        rect(c, "Activ", tap)
    contacts(c, grown(bar, -SURROUND))
    rect(c, "Metal1", grown(bar, -METAL))
    for x1, _, x2, _ in sides:
        contacts(c, (x1 + SURROUND, columns[0], x2 - SURROUND, columns[1]))
        rect(c, "Metal1", (x1 + METAL, metal[0], x2 - METAL, metal[1]))
    for x in (-CONTACT_GATE - CONTACT, l + CONTACT_GATE):
        contacts(c, (x, inset, x + CONTACT, w - inset))
    joined = inset - METAL_END, w - inset + METAL_END
    for x1, x2 in ((left + METAL, METAL_END - CONTACT_GATE), (l + CONTACT_GATE - METAL_END, right - METAL)):
        rect(c, "Metal1", (x1, joined[0], x2, joined[1]))
