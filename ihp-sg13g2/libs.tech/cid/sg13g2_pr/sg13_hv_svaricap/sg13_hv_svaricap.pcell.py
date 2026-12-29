from cid.layout import integer, length, pcell, um
from sg13g2_parts import CONTACT, METAL_END, SURROUND, contacts, grown, rect

SPACE = um(0.25)                        # Gat.b1: from a gate to the next
FIRST = um(0.73)                        # where the gates start: across, and up
FOOT = um(0.39)
BAR = um(0.5)                           # GatPoly across the gates' ends
METAL = CONTACT + 2 * METAL_END         # Metal1 up a gate, and across the ends
# For each width it may have: NWell and nBuLay from the bars' outer edges.
WELLS = {um(3.74): um((0.11, 0.35)), um(9.74): um((-0.145, 0.1))}
LENGTHS = um((0.3, 0.8))
TIES = um(10)                           # from one P+ tie to the next


@pcell
def draw(c, w: length(label="Width (3.74 or 9.74)", help="w") = um(3.74),
         l: length(label="Length (0.3 or 0.8)", help="l") = um(0.3),
         nx: integer(min=1, max=10, label="Pairs of gates", help="nx") = 1):
    """The varactor: nx pairs of gates, w by l, in an N well. One of each pair is joined to
    the bar over the gates (G2), the other to that under them (G1); W is the well."""
    if w not in WELLS or l not in LENGTHS:
        raise ValueError(f"w, l: {w / 10**6:g} by {l / 10**6:g} µm is not one modelled: w 3.74 or 9.74, l 0.3 or 0.8")
    grid = c.technology["grid"]
    step = 2 * (l + SPACE)
    right = FIRST + nx * step - SPACE
    bottom, top = FOOT, FOOT + SPACE + w            # the bars' inner edges

    # G2's gates start a space over G1's bar, and G1's end a space under G2's.
    for i in range(nx):
        for x, over in ((FIRST + i * step, True), (FIRST + i * step + l + SPACE, False)):
            y1, y2 = (bottom + SPACE, top) if over else (bottom, top - SPACE)
            rect(c, "GatPoly", (x, y1, x + l, y2))
            strip = x + (l - METAL) // 2 // grid * grid
            y1, y2 = (y1 + um(0.08), y2 - um(0.01)) if over else (y1 + um(0.01), y2 - um(0.08))
            rect(c, "Metal1", (strip, y1, strip + METAL, y2 + um(0.13)) if over
                 else (strip, y1 - um(0.13), strip + METAL, y2))
            contacts(c, (strip + METAL_END, y1 + METAL_END, strip + METAL_END + CONTACT, y2 - METAL_END))
    for name, y in (("G1", bottom - BAR), ("G2", top)):
        bar = FIRST, y, right, y + BAR
        rect(c, "GatPoly", bar)
        inside = grown(bar, -SURROUND, (CONTACT - BAR) // 2)
        contacts(c, inside)
        rect(c, "Metal1", grown(inside, METAL_END))
        c.label("TEXT", name, ((FIRST + right) // 2, y + BAR // 2))

    # The well, and its contact at the left.
    activ = FIRST - um(0.49), bottom - um(0.15), right + um(0.33), top + um(0.15)
    rect(c, "Activ", activ)
    middle = (bottom + top) // 2 // grid * grid
    tap = um(0.31), middle - um(0.43), um(0.47), middle + um(0.43)
    contacts(c, tap)
    rect(c, "Metal1", grown(tap, um(0.02), METAL_END))
    c.label("TEXT", "W", (um(0.39), middle))
    well, buried = (grown((0, bottom, 0, top), 0, BAR - inside) for inside in WELLS[w])
    rect(c, "NWell", (0, well[1], right + um(0.57), well[3]))
    rect(c, "nBuLay", (activ[0], buried[1], activ[2], buried[3]))
    c.label("TEXT", "SVaricap", (activ[0], bottom))                 # what LVS knows it by
    rect(c, "ThickGateOx", (um(-0.1), bottom - um(1.18), right + um(0.67), top + um(1.18)))

    # P+ ties, out of the well at both ends.
    n = max(1, (right - FIRST) // TIES)
    start = (FIRST + right - (n - 1) * TIES - um(0.24)) // 2 // grid * grid
    for x in (start + i * TIES for i in range(n)):
        for y in (activ[1] - um(0.76), activ[3]):
            rect(c, "Activ", (x, y, x + um(0.24), y + um(0.76)))
        for y in (activ[1] - um(0.86), activ[3] + um(0.1)):
            rect(c, "pSD", (x - um(0.1), y, x + um(0.34), y + um(0.76)))
