from cid.layout import integer, length, pcell, um

from sg13g2 import npn
from sg13g2.rules import Cnt_a, V1_a


@pcell
def draw(c, le: length(min=um(1), max=um(2.5), label="Emitter length", help="le") = um(1),
         Nx: integer(min=1, max=4, label="Emitters", help="Nx") = 1):
    """The npn transistor with a long emitter, 0.07 µm wide."""
    for x in npn.npn(c, npn.L, le, Nx):
        npn.bar(c, "Cont", x, Cnt_a, le, um(0.15))
        npn.bar(c, "Via1", x, V1_a, le, um(0.1))
        for side in -1, 1:
            npn.contacts(c, x + side * um(0.435), le)
            npn.bar(c, "Cont", x + side * um(1.14), Cnt_a, le, um(0.15))
    c.text("TEXT", f"Ae={Nx}*1*{le / um(1):.2f}*0.07", (um(1.5), um(1)), um(0.35), "sw", "R90")
