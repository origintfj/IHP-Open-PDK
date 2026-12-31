"""The MOS transistors for high frequencies: gates across, contacted at both
ends, a ring of Metal1 to them and a guard ring around that."""

from cid.layout import um

from .mos import finger_width
from .rules import GRID, NW_c, Cnt_a, Cnt_b, M1_c1, V1_a, V1_b, V1_b1, pSD_c1
from .shapes import cuts, grown, middle, rect, ring

ROW = um(0.41)                      # one row of a source or drain's contacts to the next
METAL = um(0.015), um(0.295)        # the Metal1 of the first, from the edge of Activ
METAL2 = um(0.055), um(0.255)       # and its Metal2, where it is the only one
GATE = um(0.3)                      # the width of the gates' contacts
GATE_GAP = um(0.235)                # Activ to the gates' ring, up and down
GUARD = um(0.32)                    # the guard ring's width
GUARD_GAP = um(0.36)                # the gates' ring to it
GUARD_CONTACT = um(0.08)            # and its edge to its contacts, at its sides
GUARD_END = um(0.11)                # and at an end
FIRST = um(0.065)                   # how much less than its rows Activ goes before the first gate
NEXT = um(0.03)                     # and from one gate to the next
SHORT, HIGH = um(0.14), um(1)       # gates shorter than this, and as wide as that, have more room
WIDE = um(1.52)                     # from this width on, vias are as far apart as in an array
REACH = um(0.13), um(0.17)          # GatPoly past Activ: with up to two rows, and with more
INSIDE = um(0.075), um(0.36)        # the gates' joined ends in from Activ's: with one row, and with more
JOINED = um(0.05), um(0.02)         # GatPoly there past its Metal1, across and up
JOINED_CONTACT = um(0.02)           # and that Metal1 past its contacts, across
HV = um(0.35)                       # what is around the guard ring goes so much further in thick gate oxide
IMPLANT = um(0.5), um(0.6)          # pSD of a pMOS in from the guard ring's edge, across and up
NAME = um(0.24)                     # the height of its name


def rfmos(c, name, w, l, ng, rows, metal2, gate_ring, guard, *, least, hv=False):
    """The device IHP calls name (rfnmos, rfpmosHV): ng gates, their fingers w
    wide in all and each at least so wide, with rows of contacts between them,
    up to Metal2 or not. guard is which sides of the guard ring have contacts."""
    p = name.startswith("rfpmos")
    finger = finger_width(w, ng, least)
    via_space = V1_b if finger < WIDE else V1_b1
    # The shortest gates have more room beside them.
    more = GRID if l < SHORT and finger >= HIGH else 0
    end = rows * ROW - FIRST + more                     # Activ before the first gate
    pitch = rows * ROW - NEXT + 2 * more + l            # one gate to the next
    reach = REACH[rows > 2]
    # What is around the guard ring, and around that.
    first = NW_c if p else pSD_c1
    past = first + (HV if hv else 0)

    x1, y1 = past + GUARD + GUARD_GAP + GATE + reach, past + GUARD + GUARD_GAP + GATE + GATE_GAP
    x2, y2 = x1 + finger, y1 + 2 * end + (ng - 1) * pitch + l
    rect(c, "Activ", (x1, y1, x2, y2))

    for i in range(ng + 1):
        y = y1 + i * pitch
        metal = x1 + M1_c1, y + METAL[0], x2 - M1_c1, y + METAL[1] + (rows - 1) * ROW
        rect(c, "Metal1", metal)
        if metal2:
            rect(c, "Metal2", metal if rows > 1 else (metal[0], y + METAL2[0], metal[2], y + METAL2[1]))
        for row in range(rows):
            for layer, size, space in ("Cont", Cnt_a, Cnt_b), ("Via1", V1_a, via_space):
                if layer == "Cont" or metal2:
                    low = y + row * ROW + (sum(METAL) - size) // 2 // GRID * GRID
                    cuts(c, layer, (metal[0] + M1_c1, low, metal[2] - M1_c1, low + size), size, space)
        if i < 2:
            rect(c, ("Metal1", "pin"), metal)
            c.text("TEXT", "SD"[i], ((x1 + x2) // 2, y + end // 2), GATE)

    for i in range(ng):
        y = y1 + end + i * pitch
        c.rect("GatPoly", (x1 - reach, y), (x2 + reach, y + l))
    inside = INSIDE[rows > 1]
    for x in x1 - reach - GATE, x2 + reach:
        c.rect("GatPoly", (x, y1 + inside), (x + GATE, y2 - inside))
        metal = grown((x, y1 + inside, x + GATE, y2 - inside), -JOINED[0], -JOINED[1])
        rect(c, "Metal1", metal)
        cuts(c, "Cont", grown(metal, -JOINED_CONTACT, -M1_c1), space=via_space)
        if x < x1:
            rect(c, ("Metal1", "pin"), metal)
            c.text("TEXT", "G", middle(metal), GATE)
    gates = grown((x1, y1, x2, y2), reach + GATE, GATE_GAP + GATE)
    if gate_ring:
        ring(c, "Metal1", gates, GATE)

    outer = grown(gates, GUARD_GAP + GUARD)
    left, bottom, right, top = outer
    ring(c, "Activ", outer, GUARD)
    if guard != "No":
        for y in bottom, top - GUARD:
            side = left, y, right, y + GUARD
            rect(c, "Metal1", side)
            cuts(c, "Cont", grown(side, -GUARD_CONTACT))
        tie = left, bottom + GUARD_CONTACT, right, bottom + GUARD_CONTACT + Cnt_a
        rect(c, ("Metal1", "pin"), tie)
        c.text("TEXT", "TIE", middle(tie), GUARD // 2)
    for x, sides in (left, ["Yes"]), (right - GUARD, ["Yes", "U"]):
        if guard in sides:
            side = x, bottom + GUARD, x + GUARD, top - GUARD
            rect(c, "Metal1", side)
            cuts(c, "Cont", grown(side, -GUARD_CONTACT, -GUARD_END))
    c.text("TEXT", name, ((left + right) // 2, top - GUARD // 2), NAME)

    if p:
        rect(c, "pSD", grown(outer, -IMPLANT[0], -IMPLANT[1]))
        rect(c, "NWell", grown(outer, past))
        if hv:
            rect(c, "ThickGateOx", grown(outer, first))
    else:
        ring(c, "pSD", grown(outer, first), GUARD + 2 * first)
        if hv:
            rect(c, "ThickGateOx", grown(outer, past))
