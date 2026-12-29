from cid.layout import integer, pcell, um
from sg13g2_parts import SURROUND, contacts, grown, guard, rect, ring, sides

ANODE = um((0.45, 0.45, 0.75, 1.45))    # the first one's contact, the barrier: the model's w 0.3 and l 1
ACROSS, UP = um(2.3), um(2.7)           # from one to the next
BLOCK = um(0.4)                         # nSD.block round the anode; SalBlock 0.05 more
HOLE = um(0.25)                         # the well's hole, and PWell.block, round the anode
VIA = um(0.19)                          # V1.a
VIAS = um((0.3, 0.71)), um((0.43, 0.855, 1.28))         # the first anode's: where they start
SIDE = um(0.32)                         # the cathode's Metal1 beside each anode
NEARER = um(0.02)                       # its contacts to the anode, from its middle: Cnt.b to the next one's


@pcell
def draw(c, nx: integer(min=1, max=10, label="Columns", help="nx: the anodes across") = 1,
         ny: integer(min=1, max=10, label="Rows", help="ny: the anodes up") = 1):
    """The Schottky diode: nx by ny anodes, each 0.3 by 1 µm, in an N well, in a ring of
    substrate contacts. Metal2 joins the anodes, and Metal1 the well's contacts."""
    x1, y1, x2, y2 = ANODE
    right, top = x2 + (nx - 1) * ACROSS, y2 + (ny - 1) * UP
    rows = [i * UP for i in range(ny)]
    columns = [i * ACROSS for i in range(nx)]
    anodes = [(x1 + i, y1 + j, x2 + i, y2 + j) for i in columns for j in rows]
    activ = grown((x1, y1, right, top), um(1), um(0.85))
    well = grown(activ, um(0.25))

    for a in anodes:
        rect(c, "Cont", a)
        rect(c, "Metal1", grown(a, um(0.2), SURROUND))
        rect(c, ("nSD", "block"), grown(a, BLOCK))
        rect(c, "SalBlock", grown(a, BLOCK + um(0.05)))
        rect(c, ("PWell", "block"), grown(a, HOLE))
        for x in VIAS[0]:
            for y in VIAS[1]:
                x0, y0 = x + a[0] - x1, y + a[1] - y1
                rect(c, "Via1", (x0, y0, x0 + VIA, y0 + VIA))

    rect(c, "Activ", activ)
    # The well, but for its holes: bars up between the columns of them, and across.
    edges = [well[0], *(e for i in columns for e in (x1 + i - HOLE, x2 + i + HOLE)), well[2]]
    for a, b in zip(edges[::2], edges[1::2]):
        rect(c, "NWell", (a, well[1], b, well[3]))
    edges = [well[1], *(e for j in rows for e in (y1 + j - HOLE, y2 + j + HOLE)), well[3]]
    for a, b in zip(edges[::2], edges[1::2]):
        rect(c, "NWell", (well[0], a, well[2], b))
    rect(c, ("Recog", "diode"), well)
    rect(c, "nBuLay", grown(activ, 0, um(0.02)))

    # The cathode: its contacts beside each column, joined past the last row.
    for i in columns:
        for x, by in ((activ[0] + i, NEARER), (x2 + um(1) - SIDE + i, -NEARER)):
            rect(c, "Metal1", (x, activ[1], x + SIDE, activ[3]))
            contacts(c, (x + SURROUND + by, activ[1] + SURROUND, x + SIDE - SURROUND + by, activ[3] - SURROUND))
    rect(c, "Metal1", (activ[0], activ[3], activ[2], activ[3] + um(1.055)))

    # The anodes: Metal2 up each column, joined before the first row.
    foot = y1 - um(1.145)
    rect(c, "Metal2", (activ[0] - um(0.03), foot - um(1.12), activ[2] + um(0.03), foot))
    for i in columns:
        rect(c, "Metal2", (x1 + i - um(0.155), foot, x2 + i + um(0.155), top + um(0.555)))

    # The substrate's contact, at the sides only: Metal1 comes in at the ends.
    inner, width = (well[0] - um(1.2), well[1] - um(1.43), well[2] + um(1.2), well[3] + um(1.07)), um(0.3)
    guard(c, inner, width, um(0.1))
    for side in sides(inner, grown(inner, width))[:2]:
        rect(c, "Metal1", side)
        contacts(c, grown(side, -SURROUND))
    ring(c, ("PWell", "block"), well,
         (well[0] - um(0.83), well[1] - um(1.19), well[2] + um(0.83), well[3] + um(0.83)))
    rect(c, "ThickGateOx", grown(inner, width + um(0.27)))          # TGO.a
