"""The MOS transistors: fingers side by side, their gates upright, contacts to
the source or drain beside each."""

from .rules import (M1_c1, NW_c, NW_c1, TGO_a, TGO_c, Cnt_a, Cnt_b, Cnt_c, Cnt_f, Gat_c, Gat_d, pSD_c, pSD_i,
                    pSD_i1)
from .shapes import cuts, grid, grown, heat, middle, rect

SQUARE = Cnt_a + 2 * Cnt_c              # Activ around one contact


def finger_width(w, ng, least):
    """The width of each of ng fingers, w in all."""
    finger = grid(w // ng)
    if finger < least:
        raise ValueError(f"w: {ng} fingers of it are {finger / 1e6} µm wide each, not at least {least / 1e6} µm")
    return finger


def mos(c, name, w, l, ng, *, least, hv=False, pins=True):
    """The device IHP calls name (nmos, pmosHV): ng gates, their fingers w wide
    in all and each at least so wide."""
    p = name.startswith("pmos")
    finger = finger_width(w, ng, least)
    # A finger narrower than a contact's Activ has that at each contact, its
    # gates further away; the finger is in the middle of it, up from 0.
    extra = max(SQUARE - finger, 0)
    low = grid(extra // 2)
    high = low + finger
    gap = Cnt_c + Gat_d if extra else Cnt_f
    # Metal1 is as high as the finger, and enough for a contact.
    lowest = low - (extra - low) + Cnt_c - M1_c1
    metal = min(low, lowest), max(high, lowest + Cnt_a + 2 * M1_c1)

    def terminal(x, pin):
        """A source or drain, its contacts from x, and its pin."""
        c.rect("Activ", (x - Cnt_c, 0), (x - Cnt_c + SQUARE, SQUARE))
        cuts(c, "Cont", (x, Cnt_c, x + Cnt_a, high + low - Cnt_c))
        for layer in "Metal1", *([("Metal1", "pin")] if pin and pins else []):
            c.rect(layer, (x, metal[0]), (x + Cnt_a, metal[1]))

    x = Cnt_c
    terminal(x, True)
    for i in range(ng):
        gate = x + Cnt_a + gap, low - Gat_c, x + Cnt_a + gap + l, high + Gat_c
        rect(c, "GatPoly", gate)
        heat(c, "HeatTrans", gate, "pmos" if p else name)
        if i == 0:
            c.label("TEXT", name, middle(gate))
            if pins:
                rect(c, ("GatPoly", "pin"), gate)
        x = gate[2] + gap
        terminal(x, i == 0)

    activ = 0, low, x + Cnt_a + Cnt_c, high
    rect(c, "Activ", activ)
    if p:
        rect(c, "pSD", grown(activ, pSD_c, pSD_i1 if hv else pSD_i))
        well = grown((0, 0, activ[2], high + low), NW_c1 if hv else NW_c)
        rect(c, "NWell", well)
        if hv:
            rect(c, "ThickGateOx", well)
    elif hv:
        rect(c, "ThickGateOx", grown(activ, TGO_a, Gat_c + TGO_c))
