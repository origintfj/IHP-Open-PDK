from cid.layout import pcell, um
from sg13g2_mos import FINGERS, GATE_CONTACTS, GATE_STRAP, WIDTH, draw as mos, gate_length


@pcell
def draw(c, w: WIDTH = um(0.6), l: gate_length(um(0.13)) = um(0.13), ng: FINGERS = 1,
         gate_contacts: GATE_CONTACTS = "both", gate_strap: GATE_STRAP = True):
    """The 1.2 V PMOS transistor: w in all, in ng fingers, as its model takes them."""
    mos(c, w, l, ng, gate_contacts, gate_strap, pmos=True)
