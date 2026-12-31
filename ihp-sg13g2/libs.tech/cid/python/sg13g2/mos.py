"""The MOS transistors: fingers side by side, their gates upright, contacts to
the source or drain beside each, and, if asked for, to the gates at their ends."""

from cid.layout import boolean, choice, um

from .rules import (GRID, M1_b, M1_c1, NW_c, NW_c1, TGO_a, TGO_c, Cnt_a, Cnt_c, Cnt_d, Cnt_e, Cnt_f, Gat_c, Gat_d,
                    pSD_c, pSD_i, pSD_i1)
from .shapes import cuts, grid, grown, heat, middle, rect

SQUARE = Cnt_a + 2 * Cnt_c              # Activ around one contact
PAD = Cnt_a + 2 * Cnt_d                 # and GatPoly

# The parameters of the gates' contacts.
CONTACTS = choice("none", "top", "bottom", "both", label="Gate Contacts",
                  help="gate_contacts: which ends of each gate have them")
STRAP = boolean(label="Gates Joined", help="gate_strap: Metal1 joins the gates at their contacts")


def finger_width(w, ng, least):
    """The width of each of ng fingers, w in all."""
    finger = grid(w // ng)
    if finger < least:
        raise ValueError(f"w: {ng} fingers of it are {finger / 1e6} µm wide each, not at least {least / 1e6} µm")
    return finger


def mos(c, name, w, l, ng, contacts, strap, *, least, hv=False, pins=True):
    """The device IHP calls name (nmos, pmosHV): ng gates, their fingers w wide
    in all and each at least so wide, contacts and strap as CONTACTS and STRAP
    have them."""
    p = name.startswith("pmos")
    finger = finger_width(w, ng, least)
    # A finger narrower than a contact's Activ has that at each contact, its
    # gates further away; the finger is in the middle of it, up from 0.
    extra = max(SQUARE - finger, 0)
    low = grid(extra // 2)
    high = low + finger
    top = finger + extra                # of the Activ at the contacts
    gap = Cnt_c + Gat_d if extra else Cnt_f
    # Metal1 is as high as the finger, and enough for a contact.
    metal = min(low, Cnt_c - M1_c1), max(high, Cnt_c + Cnt_a + M1_c1)

    def terminal(x, pin):
        """A source or drain, its contacts from x, and its pin."""
        c.rect("Activ", (x - Cnt_c, 0), (x - Cnt_c + SQUARE, SQUARE))
        cuts(c, "Cont", (x, Cnt_c, x + Cnt_a, top - Cnt_c))
        for layer in "Metal1", *([("Metal1", "pin")] if pin and pins else []):
            c.rect(layer, (x, metal[0]), (x + Cnt_a, metal[1]))

    # Where the gates' contacts start and end, up: clear of the Activ that is
    # as wide as they are, and of the terminals' Metal1.
    activ = extra - low if l < PAD else 0           # how far that goes past the finger
    past = max(activ + Cnt_e, metal[1] - high + M1_b)
    rows = {"top": (high + past, high + past + Cnt_a), "bottom": (low - past - Cnt_a, low - past)}
    rows = [rows[end] for end in rows if contacts in (end, "both")]
    side = max(grid((PAD - l + GRID) // 2), 0)      # GatPoly beside a gate, there

    x = Cnt_c
    terminal(x, True)
    for i in range(ng):
        gate = x + Cnt_a + gap, low - Gat_c, x + Cnt_a + gap + l, high + Gat_c
        rect(c, "GatPoly", gate)
        heat(c, "HeatTrans", gate, "pmos" if p else name)
        if i == 0:
            c.text("TEXT", name, middle(gate), um(0.1), orient="R90")
            if pins:
                rect(c, ("GatPoly", "pin"), gate)
        for y1, y2 in rows:
            contact = gate[0] - side + Cnt_d, y1, gate[2] + side - Cnt_d, y2
            rect(c, "GatPoly", grown(contact, Cnt_d))
            cuts(c, "Cont", contact)
            on = Cnt_a + 2 * gap + l if strap and i + 1 < ng else 0     # to the next gate's
            c.rect("Metal1", (contact[0] - M1_c1, y1), (contact[2] + M1_c1 + on, y2))
        x = gate[2] + gap
        terminal(x, i == 0)

    island = 0, low, x + Cnt_a + Cnt_c, high
    rect(c, "Activ", island)
    if p:
        rect(c, "pSD", grown(island, pSD_c, pSD_i1 if hv else pSD_i))
        well = grown((0, 0, island[2], top), NW_c1 if hv else NW_c)
        rect(c, "NWell", well)
        if hv:
            rect(c, "ThickGateOx", well)
    elif hv:
        rect(c, "ThickGateOx", grown(island, TGO_a, Gat_c + TGO_c))
