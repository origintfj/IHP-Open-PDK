from cid.layout import integer, length, pcell, um

from sg13g2 import npn
from sg13g2.rules import Cnt_a


@pcell
def draw(c, le: length(min=um(1), max=um(5), label="Emitter length", help="le") = um(1),
         Nx: integer(min=1, max=8, label="Emitters", help="Nx") = 1):
    """The high-voltage npn transistor, its emitter 0.12 µm wide."""
    for x in npn.npn(c, npn.V, le, Nx):
        npn.bar(c, "Cont", x, Cnt_a, le, um(0.06))
        npn.vias(c, x, le)
        for side in -1, 1:
            npn.contacts(c, x + side * um(0.44), le)
            npn.contacts(c, x + side * um(0.99), le)
    c.text("TEXT", f"Ae={Nx}*{le / um(1):.2f}*0.12", (um(1.5), um(1)), um(0.35), "sw", "R90")
