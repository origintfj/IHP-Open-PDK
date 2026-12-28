"""The transistors' layout, shared by the parametric cells of sg13g2_pr:
sg13_lv_nmos, sg13_lv_pmos, sg13_hv_nmos and sg13_hv_pmos.

  draw(c, w, l, ng, gate_contacts, gate_strap, pmos=False, hv=False)

and their parameters' kinds: WIDTH, gate_length(least), FINGERS,
GATE_CONTACTS and GATE_STRAP.

Gates run up the page, side by side, on one strip of diffusion that
starts at (0, 0), with a column of contacts and Metal1 at each end and
between gates: drain first, then source, and so on. A diffusion or gate
narrower than a contact's pad widens to one at its contacts, which move
out to keep their distance.
"""

from cid.layout import boolean, choice, integer, length, um

# IHP's rules (SG13G2_os_layout_rules.pdf), by its names for them.
CONTACT = um(0.16)                      # Cnt.a
CONTACT_SPACE = um(0.18)                # Cnt.b
SURROUND = um(0.07)                     # Cnt.c, Cnt.d: Activ, GatPoly round a contact
CONTACT_GATE = um(0.11)                 # Cnt.f: a diffusion's contact to a gate
CONTACT_ACTIV = um(0.14)                # Cnt.e: a gate's contact to Activ
POLY_ACTIV = um(0.07)                   # Gat.d
GATE_END = um(0.18)                     # Gat.c: a gate past Activ
METAL_SPACE = um(0.18)                  # M1.b
METAL_END = um(0.05)                    # M1.c1: Metal1 past a contact, on two sides
IMPLANT = um(0.18)                      # pSD.c: pSD round P+ Activ
THICK = um(0.27)                        # TGO.a: ThickGateOx round Activ
THICK_GATE = um(0.355)                  # TGO.c, 0.34 round a gate, and TGO.f, 0.86 high at w 0.15
PAD = CONTACT + 2 * SURROUND            # a contact's Activ or GatPoly

WIDTH = length(min=um(0.15), label="Total width", help="w: of all the fingers")
FINGERS = integer(min=1, label="Fingers", help="ng: the gates the width is divided among")
GATE_CONTACTS = choice("both", "top", "bottom", "none", label="Gate contacts",
                       help="gate_contacts: which ends of each gate have them")
GATE_STRAP = boolean(label="Gates joined", help="gate_strap: Metal1 joins the gates at their contacts")


def gate_length(least):
    return length(min=least, label="Gate length", help="l")


def _row(c, x1, y1, x2, y2):
    """A row or column of contacts, as many as fit, in the middle of the
    box, one contact wide or high."""
    grid = c.technology["grid"]
    pitch = CONTACT + CONTACT_SPACE

    def starts(a, b):
        n = (b - a + CONTACT_SPACE) // pitch
        first = a + (b - a - (n * pitch - CONTACT_SPACE)) // 2 // grid * grid
        return [first + i * pitch for i in range(n)]

    for x in starts(x1, x2):
        for y in starts(y1, y2):
            c.rect("Cont", (x, y), (x + CONTACT, y + CONTACT))


def draw(c, w, l, ng, gate_contacts, gate_strap, pmos=False, hv=False):
    grid = c.technology["grid"]
    if w % (ng * grid):
        raise ValueError(f"w: {w / 10**6:g} µm in {ng} fingers is not on the {grid / 10**6:g} µm grid")
    w //= ng                            # each finger's
    if w < um(0.15):
        raise ValueError(f"w: a finger is {w / 10**6:g} µm wide, less than 0.15 µm")

    # Across: columns of contacts and gates, by turns.
    narrow, short = w < PAD, l < PAD
    past = max(CONTACT_GATE, POLY_ACTIV + SURROUND) if narrow else CONTACT_GATE
    pitch = CONTACT + 2 * past + l
    columns = [SURROUND + i * pitch for i in range(ng + 1)]
    gates = [x + CONTACT + past for x in columns[:-1]]
    width = columns[-1] + CONTACT + SURROUND

    # Up: a gate's contact clear of Activ, its pad of a diffusion's pad, and
    # its Metal1 of a column's.
    low, high = (min(0, (w - PAD) // 2 // grid * grid), max(w, (w - PAD) // 2 // grid * grid + PAD))
    clear = max(CONTACT_ACTIV, POLY_ACTIV + SURROUND)
    ends = {"top": max((high if short else w) + clear, high - SURROUND + METAL_SPACE),
            "bottom": min((low if short else 0) - clear, low + SURROUND - METAL_SPACE) - CONTACT}
    contacted = {"both": ("top", "bottom"), "none": ()}.get(gate_contacts, (gate_contacts,))
    top = ends["top"] + CONTACT + SURROUND if "top" in contacted else w + GATE_END
    bottom = ends["bottom"] - SURROUND if "bottom" in contacted else -GATE_END

    c.rect("Activ", (0, 0), (width, w))
    for x in columns:
        if narrow:
            c.rect("Activ", (x - SURROUND, low), (x + CONTACT + SURROUND, high))
        y1, y2 = low + SURROUND, high - SURROUND
        _row(c, x, y1, x + CONTACT, y2)
        c.rect("Metal1", (x - METAL_END, y1), (x + CONTACT + METAL_END, y2))

    for x in gates:
        c.rect("GatPoly", (x, bottom), (x + l, top))
    pad = max(l, PAD)                   # a gate's width at its contacts
    for y in (ends[e] for e in contacted):
        row = [(x + (l - pad) // 2 // grid * grid + SURROUND, pad - 2 * SURROUND) for x in gates]
        for x, across in row:
            if short:
                c.rect("GatPoly", (x - SURROUND, y - SURROUND), (x + across + SURROUND, y + CONTACT + SURROUND))
            _row(c, x, y, x + across, y + CONTACT)
            c.rect("Metal1", (x - METAL_END, y), (x + across + METAL_END, y + CONTACT))
        if gate_strap and ng > 1:
            c.rect("Metal1", (row[0][0] - METAL_END, y), (row[-1][0] + row[-1][1] + METAL_END, y + CONTACT))

    def around(layer, x1, y1, x2, y2, by):
        c.rect(layer, (x1 - by, y1 - by), (x2 + by, y2 + by))

    if pmos:
        around("NWell", 0, low, width, high, um(0.62) if hv else um(0.31))      # NW.c1, NW.c
        around("pSD", 0, low, width, high, IMPLANT)
        around("pSD", gates[0], 0, gates[-1] + l, w, um(0.40) if hv else um(0.30))      # pSD.i1, pSD.i
    if hv:
        c.rect("ThickGateOx", (-THICK, min(low - THICK, -THICK_GATE)),
               (width + THICK, max(high + THICK, w + THICK_GATE)))
