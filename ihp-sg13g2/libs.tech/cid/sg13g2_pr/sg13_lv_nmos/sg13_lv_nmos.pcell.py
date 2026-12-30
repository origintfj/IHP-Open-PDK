from cid.layout import integer, length, pcell, um

from sg13g2 import rings
from sg13g2.mos import CONTACTS, STRAP, mos

W, L = um(0.15), um(0.13)                   # the least


@pcell
def draw(c, w: length(min=W, label="Width", help="w, of all the fingers") = um(0.15),
         l: length(min=L, label="Length", help="l") = um(0.13),
         ng: integer(min=1, label="Number of Gates", help="ng") = 1,
         gate_contacts: CONTACTS = "none", gate_strap: STRAP = True,
         guardRingType: rings.PSUB = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The low-voltage NMOS transistor."""
    mos(c, "nmos", w, l, ng, gate_contacts, gate_strap, least=W)
    rings.around(c, guardRingType, guardRingDistance)
