from cid.layout import integer, length, pcell, um

from sg13g2 import rings
from sg13g2.mos import CONTACTS, STRAP, mos

W, L = um(0.3), um(0.4)                   # the least


@pcell
def draw(c, w: length(min=W, label="Width", help="w, of all the fingers") = um(0.3),
         l: length(min=L, label="Length", help="l") = um(0.4),
         ng: integer(min=1, label="Number of Gates", help="ng") = 1,
         gate_contacts: CONTACTS = "none", gate_strap: STRAP = True,
         guardRingType: rings.NWELL = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The high-voltage PMOS transistor."""
    mos(c, "pmosHV", w, l, ng, gate_contacts, gate_strap, least=W, hv=True)
    rings.around(c, guardRingType, guardRingDistance)
