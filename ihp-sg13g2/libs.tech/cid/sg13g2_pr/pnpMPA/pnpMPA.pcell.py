from cid.layout import length, pcell, um
from sg13g2_parts import IMPLANT, SURROUND, contacts, grown, guard, rect, ring, sides

EMITTER = um(0.21), IMPLANT             # pSD past the emitter, across and up
BASE = um(0.18)                         # its Activ from that pSD
BASE_LEAST = um(0.3)                    # how thick it is at its sides: half the emitter, or this
BASE_ENDS = um(0.29)                    # and at its ends
BURIED = um(0.05)                       # nBuLay past the base
WELL = um(0.31)                         # NW.c
COLLECTOR = um(0.7)                     # its Activ from the well
METAL = um(0.02)                        # Metal1 inside Activ


@pcell
def draw(c, w: length(min=um(0.3), max=um(2), label="Emitter width", help="w") = um(0.7),
         l: length(min=um(0.68), max=um(1000), label="Emitter length", help="l") = um(2)):
    """The PNP transistor: P+ emitter, w by l and centred at (0, 0), in an N well, its base,
    in a ring of substrate contacts, its collector."""
    grid = c.technology["grid"]
    x, y = -(w // 2 // grid * grid), -(l // 2 // grid * grid)
    emitter = x, y, x + w, y + l
    rect(c, "Activ", emitter)
    rect(c, "pSD", grown(emitter, *EMITTER))
    rect(c, "Metal1", grown(emitter, -METAL))
    contacts(c, grown(emitter, -SURROUND))

    inner = grown(grown(emitter, *EMITTER), BASE)
    base = grown(inner, max(-x, BASE_LEAST), BASE_ENDS)
    ring(c, "Activ", inner, base)
    ring(c, "Metal1", grown(inner, METAL), grown(base, -METAL))
    for side in sides(inner, base)[:2]:
        contacts(c, grown(side, -SURROUND))
    rect(c, "nBuLay", grown(base, BURIED))
    well = grown(base, WELL)
    rect(c, "NWell", well)

    inner, width = grown(well, COLLECTOR), um(0.35)
    guard(c, inner, width, um(0.2))
    ring(c, "Metal1", inner, grown(inner, width))
    for side in sides(inner, grown(inner, width)):
        contacts(c, grown(side, -SURROUND))
