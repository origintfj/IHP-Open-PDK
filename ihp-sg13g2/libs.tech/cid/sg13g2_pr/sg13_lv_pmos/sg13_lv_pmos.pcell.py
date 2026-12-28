from cid.layout import choice, integer, length, pcell, um
from sg13g2_mos import draw as mos


@pcell
def draw(c, w: length(min=um(0.15)) = um(0.6), l: length(min=um(0.13)) = um(0.13), ng: integer(min=1) = 1,
         gate_contacts: choice("both", "top", "bottom", "none") = "both", gate_strap: bool = True):
    """The 1.2 V PMOS transistor: w in all, in ng fingers, as its model takes them."""
    mos(c, w, l, ng, gate_contacts, gate_strap, pmos=True)
