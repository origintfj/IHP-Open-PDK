from cid.layout import integer, pcell, um

from sg13g2.rules import V1_a, V1_b
from sg13g2.shapes import contacts, cuts, grown, rect, ring

MIDDLE = um(0.6), um(0.95)                  # the first contact's
STEP = um(2.3), um(2.7)                     # and to the next ones
CONTACT = um(0.15), um(0.5)                 # half its width and height


@pcell
def draw(c, Nx: integer(min=1, max=10, label="Columns", help="Nx") = 1,
         Ny: integer(min=1, max=10, label="Rows", help="Ny") = 1):
    """The Schottky diode: contacts of 0.3 µm by 1 µm to the substrate, on
    nBuLay and in an NWell that is the cathode."""
    x1, y1 = MIDDLE
    xs = [x1 + i * STEP[0] for i in range(Nx)]
    ys = [y1 + i * STEP[1] for i in range(Ny)]
    x2, y2 = xs[-1], ys[-1]
    for x in xs:
        for y in ys:
            _contact(c, x, y)
        # The well's contacts on both sides, and the anode's Metal2.
        low, high = y1 - um(1.35), y2 + um(1.35)
        for side in x - um(0.97), x + um(0.97):
            contacts(c, (side - um(0.14), low, side + um(0.14), high), um(0.06), um(0.09))
        for left in x - um(1.15), x + um(1.11):
            c.rect("Metal1", (left, low), (left + um(0.04), high))
        c.rect("Metal2", (x - um(0.305), y1 - um(1.645)), (x + um(0.305), y2 + um(1.055)))

    minus = x1 - um(1.15), high, x2 + um(1.15), high + um(1.055)
    plus = x1 - um(1.18), y1 - um(2.765), x2 + um(1.18), y1 - um(1.645)
    for metal, box in ("Metal1", minus), ("Metal2", plus):
        rect(c, metal, box)
        rect(c, (metal, "pin"), box)
    middles = x1, y1, x2, y2
    well = grown(middles, um(1.4), um(1.6))
    rect(c, ("Recog", "diode"), well)
    rect(c, "nBuLay", grown(middles, um(1.15), um(1.37)))

    # The substrate's tie around them, contacts on its left and right.
    implant = x1 - um(3), y1 - um(3.43), x2 + um(3), y2 + um(3.07)
    ring(c, "pSD", implant, um(0.5))
    activ = grown(implant, um(-0.1))
    ring(c, "Activ", activ, um(0.3))
    for left in activ[0], activ[2] - um(0.3):
        box = left, activ[1] + um(0.3), left + um(0.3), activ[3] - um(0.3)
        contacts(c, box, um(0.07), um(0.09))
        rect(c, ("Metal1", "pin"), box)
    rect(c, "ThickGateOx", grown(implant, um(0.17)))
    a1, b1, a2, b2 = x1 - um(2.23), y1 - um(2.79), x2 + um(2.23), y2 + um(2.43)
    for box in ((a1, b1, a2, well[1]), (a1, well[3], a2, b2), (a1, well[1], well[0], well[3]),
                (well[2], well[1], a2, well[3])):
        rect(c, ("PWell", "block"), box)
    c.text("TEXT", "schottky", (um(0.018), um(-0.59)), um(0.28))


def _contact(c, x, y):
    """A contact, all that is on it, and the well's opening below it."""
    contact = grown((x, y, x, y), *CONTACT)
    rect(c, "Cont", contact)
    metal = grown(contact, um(0.2), um(0.07))
    rect(c, "Metal1", metal)
    for left in x - um(0.205), x + um(0.205):
        cuts(c, "Via1", grown((left, y, left, y), V1_a // 2, um(0.52)), V1_a, V1_b)
    for layer, box in ((("nSD", "block"), grown(contact, um(0.4))), ("SalBlock", grown(contact, um(0.45))),
                       ("Activ", grown(contact, um(1), um(0.85))), (("PWell", "block"), grown(contact, um(0.25)))):
        rect(c, layer, box)
    around = grown(contact, um(1.25), um(1.1))
    x1, y1, x2, y2 = grown(contact, um(0.25))
    for box in ((around[0], around[1], around[2], y1), (around[0], y2, around[2], around[3]),
                (around[0], y1, x1, y2), (x2, y1, around[2], y2)):
        rect(c, "NWell", box)
