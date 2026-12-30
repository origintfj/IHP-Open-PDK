from cid.layout import integer, pcell, um

from sg13g2 import npn
from sg13g2.rules import V1_a
from sg13g2.shapes import grown, heat

STEP = um(1.85)                             # one emitter to the next
HALF = um(0.925)                            # half the width of each


@pcell
def draw(c, Nx: integer(min=1, max=10, label="Emitters", help="Nx") = 1):
    """The npn transistor, its emitter 0.07 µm by 0.9 µm."""
    last = (Nx - 1) * STEP
    for x in range(0, last + 1, STEP):
        _emitter(c, x)

    # Collector, base and emitter, across them all.
    collector = -HALF, um(1.01), last + HALF, um(1.25)
    if Nx > 1:
        collector = -HALF, um(1.02), last + HALF, um(1.46)
    base = um(-0.975), um(-1.26), last + um(0.975), um(-1.02)
    for name, box in ("C", collector), ("B", base):
        c.rect("Metal1", box[:2], box[2:])
        npn.pin(c, "Metal1", name, box)
    c.rect("Metal2", (-HALF, um(-0.785)), (last + HALF, um(0.77)))
    npn.pin(c, "Metal2", "E", (um(-0.745), um(-0.785), last + um(0.745), um(0.77)))

    npn.substrate(c, (um(-3.35), um(-3.33), last + um(3.35), um(3.78)))
    c.text("TEXT", "npn13G2", (um(0.015), um(2.31)), um(0.35))
    c.text("TEXT", f"Ae={Nx}*1*0.07*0.90", (um(-1.977), um(-2.546)), um(0.35), "sw", "R90")


def _emitter(c, x):
    def rect(layer, half, low, high):
        c.rect(layer, (x - half, low), (x + half, high))

    def outline(layer, right):
        """What is the same on both sides, by its right edge going up."""
        c.polygon(layer, [(x + a, y) for a, y in right] + [(x - a, y) for a, y in reversed(right)])

    window = x - um(0.035), um(-0.45), x + um(0.035), um(0.45)
    c.rect("EmWind", window[:2], window[2:])
    heat(c, "HeatTrans", grown(window, npn.HEAT), "npn13G2")
    rect("Activ", HALF, um(0.98), um(1.28))
    outline(("Activ", "mask"), [(um(0.235), um(-0.83)), (um(0.445), um(-0.62)), (HALF, um(-0.62)), (HALF, um(0.98))])
    outline(("nSD", "block"), [(um(0.975), um(-2.43)), (um(0.975), um(-0.9)), (um(0.555), um(-0.48)),
                               (um(0.555), um(0.69)), (um(0.305), um(0.94))])
    rect("Cont", um(0.825), um(1.05), um(1.21))
    rect("Cont", um(0.76), um(-1.22), um(-1.06))
    rect("Metal1", um(0.35), um(-0.785), um(0.77))
    for y in range(um(-0.72), um(0.52), um(0.41)):
        for left in um(-0.3), um(0.11):
            c.rect("Via1", (x + left, y), (x + left + V1_a, y + V1_a))
