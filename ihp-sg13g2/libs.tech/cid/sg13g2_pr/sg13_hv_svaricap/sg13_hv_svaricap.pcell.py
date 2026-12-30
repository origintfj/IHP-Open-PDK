from cid.layout import choice, integer, pcell, um

from sg13g2 import rings
from sg13g2.rules import M1_c1
from sg13g2.shapes import contacts, grid, middle, rect

LEFT, LOW = um(0.73), um(0.39)              # the gates' corner, from the NWell's
GAP = um(0.25)                              # gate to gate, and how far each other one is up
RAIL = um(0.5)                              # the width of what joins the gates
OUT = um(0.15)                              # Activ past the gates
TIE = um(0.24), um(0.76)                    # one of the P+ ties at its edges
TIES = um(10)                               # and one to the next
# NWell and nBuLay, in from the rails' outer edges, by the gates' width.
IN = {"3.74u": (um(0.11), um(0.35)), "9.74u": (um(-0.145), um(0.1))}


@pcell
def draw(c, w: choice("3.74u", "9.74u", label="Width", help="w") = "3.74u",
         l: choice("0.3u", "0.8u", label="Length", help="l") = "0.3u",
         Nx: integer(min=1, max=10, label="Columns", help="Nx") = 1,
         guardRingType: rings.NWELL = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The MOS varactor: gates that are G1's and G2's in turn, in an NWell of
    their own."""
    well, buried = IN[w]
    w, l = um(float(w[:-1])), um(float(l[:-1]))
    step = 2 * (l + GAP)
    right, high = LEFT + Nx * step - GAP, LOW + GAP + w
    for i in range(Nx):
        x = LEFT + i * step
        _gate(c, (x, LOW + GAP, x + l, high), 1)
        x += l + GAP
        _gate(c, (x, LOW, x + l, high - GAP), -1)

    # What joins the gates, G1's below and G2's above.
    for name, low in ("G1", LOW - RAIL), ("G2", high):
        c.rect("GatPoly", (LEFT, low), (right, low + RAIL))
        y = low + RAIL // 2
        rail = LEFT + um(0.02), y - um(0.13), right - um(0.02), y + um(0.13)
        contacts(c, rail)
        _pin(c, name, rail)
    y = LOW + GAP + (w - GAP) // 2          # the well's
    contacts(c, (um(0.29), y - um(0.48), um(0.49), y + um(0.48)), um(0.02), M1_c1)
    _pin(c, "W", (um(0.29), grid(y) - um(0.47), um(0.49), grid(y) + um(0.47)))

    for x in _ties(right - LEFT, step - GAP):
        for y1, implant in (high + OUT, um(0.1)), (LOW - OUT - TIE[1], um(-0.1)):
            c.rect("Activ", (x, y1), (x + TIE[0], y1 + TIE[1]))
            c.rect("pSD", (x - um(0.1), y1 + implant), (x + TIE[0] + um(0.1), y1 + implant + TIE[1]))

    c.rect("Activ", (um(0.24), LOW - OUT), (right + um(0.33), high + OUT))
    c.rect("NWell", (0, LOW - RAIL + well), (right + um(0.57), high + RAIL - well))
    c.rect("nBuLay", (um(0.24), LOW - RAIL + buried), (right + um(0.33), high + RAIL - buried))
    c.rect("ThickGateOx", (um(-0.1), LOW - um(1.18)), (right + um(0.67), high + um(1.18)))
    c.text("TEXT", "SVaricap", (um(0.24), LOW - RAIL + buried + um(0.35)), um(0.25), "w")
    rings.around(c, guardRingType, guardRingDistance)


def _gate(c, box, way):
    """A gate and its contacts, its Metal1 to the rail above it (1) or below."""
    rect(c, "GatPoly", box)
    x, (_, low, _, high) = middle(box)[0], box
    ends = (low + um(0.08), high - um(0.01)) if way > 0 else (low + um(0.01), high - um(0.08))
    contacts(c, (x - um(0.13), ends[0], x + um(0.13), ends[1]))
    y = high if way > 0 else low
    c.rect("Metal1", (x - um(0.13), y - um(0.12)), (x + um(0.13), y + um(0.12)))


def _pin(c, name, box):
    rect(c, ("Metal1", "pin"), box)
    c.text("TEXT", name, middle(box), min(box[2] - box[0], box[3] - box[1]) // 2)


def _ties(across, pair):
    """Where each P+ tie starts, over gates so far across; the first is no
    nearer their left than the middle of a pair of them."""
    n = (across - TIE[0]) // TIES + 1

    def first():
        return LEFT + grid((across - TIE[0] - (n - 1) * TIES) // 2)

    if n > 1 and first() < LEFT + grid((pair - TIE[0]) // 2):
        n -= 1
    return [first() + i * TIES for i in range(n)]
