from cid.layout import integer, pcell, um
from sg13g2_parts import grown, guard, rect

PITCH = um(1.85)                        # from one emitter to the next
VIA = um(0.19)                          # V1.a
# One transistor's shapes, its emitter centred at (0, 0).
EMITTER = um((-0.035, -0.45, 0.035, 0.45))
BOXES = {"EmWind": EMITTER, "HeatTrans": grown(EMITTER, um(0.05)),
         "Activ": um((-0.925, 0.98, 0.925, 1.28)), "Metal1": um((-0.35, -0.785, 0.35, 0.77))}
CONTACTS = um(((-0.825, 1.05, 0.825, 1.21), (-0.76, -1.22, 0.76, -1.06)))       # collector's, base's
MASK = um([(-0.235, -0.83), (-0.445, -0.62), (-0.925, -0.62), (-0.925, 0.98),
           (0.925, 0.98), (0.925, -0.62), (0.445, -0.62), (0.235, -0.83)])
BLOCK = um([(-0.975, -2.43), (-0.975, -0.9), (-0.555, -0.48), (-0.555, 0.69), (-0.305, 0.94),
            (0.305, 0.94), (0.555, 0.69), (0.555, -0.48), (0.975, -0.9), (0.975, -2.43)])


@pcell
def draw(c, nx: integer(min=1, max=10, label="Emitters", help="nx") = 1):
    """The high speed NPN: nx emitters of 0.07 by 0.9 µm, side by side, in a ring of
    substrate contact. Metal1 joins the bases and the collectors, Metal2 the emitters."""
    for i in range(nx):
        x = i * PITCH
        for layer, (x1, y1, x2, y2) in BOXES.items():
            rect(c, layer, (x1 + x, y1, x2 + x, y2))
        for x1, y1, x2, y2 in CONTACTS:
            rect(c, "Cont", (x1 + x, y1, x2 + x, y2))
        for layer, vertices in ((("Activ", "mask"), MASK), (("nSD", "block"), BLOCK)):
            c.polygon(layer, [(vx + x, vy) for vx, vy in vertices])
        for vx in um((-0.3, 0.11)):
            for vy in um((-0.72, -0.31, 0.1, 0.51)):
                rect(c, "Via1", (vx + x, vy, vx + x + VIA, vy + VIA))

    last = (nx - 1) * PITCH
    rect(c, "Metal1", (um(-0.975), um(-1.26), last + um(0.975), um(-1.02)))
    rect(c, "Metal1", (um(-0.925), um(1.01), last + um(0.925), um(1.25) if nx == 1 else um(1.46)))
    emitter = um(-0.925), um(-0.785), last + um(0.925), um(0.77)
    rect(c, "Metal2", emitter)
    trans = um(-2.45), um(-2.43), last + um(2.45), um(2.88)
    rect(c, "TRANS", trans)
    # What DRC knows it by: its name, and its emitter's pin, named.
    c.label("TEXT", "npn13G2", (0, 0))
    rect(c, ("Metal2", "pin"), emitter)
    c.label("TEXT", "E", (0, 0))
    guard(c, grown(trans, um(0.2)), um(0.5), um(0.2))
