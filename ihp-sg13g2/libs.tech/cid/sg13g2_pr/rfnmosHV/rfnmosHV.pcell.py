from cid.layout import boolean, choice, integer, length, pcell, um

from sg13g2.rfmos import rfmos

W, L = um(0.33), um(0.45)                   # the least


@pcell
def draw(c, w: length(min=W, label="Width", help="w, of all the fingers") = um(1),
         l: length(min=L, label="Length", help="l") = um(0.72),
         ng: integer(min=1, label="Number of Gates", help="ng") = 1,
         cnt_rows: integer(min=1, label="Contact rows", help="cnt_rows") = 1,
         Met2Cont: boolean(label="Metal2 contact", help="Met2Cont") = True,
         gat_ring: boolean(label="Gate ring", help="gat_ring") = True,
         guard_ring: choice("Yes", "No", "U", "Top+Bottom", label="Guard ring", help="guard_ring") = "Yes"):
    """The high-voltage NMOS transistor for high frequencies."""
    rfmos(c, "rfnmosHV", w, l, ng, cnt_rows, Met2Cont, gat_ring, guard_ring, least=W, hv=True)
