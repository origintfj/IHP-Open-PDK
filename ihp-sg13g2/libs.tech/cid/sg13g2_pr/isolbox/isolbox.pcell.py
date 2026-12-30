from cid.layout import boolean, choice, length, pcell, um

from sg13g2.rules import NW_e
from sg13g2.shapes import contacts, grown, rect, ring

SIZE = {"min": um(0.99), "max": um(9990)}


@pcell
def draw(c, l: length(**SIZE, label="Length", help="l") = um(3), w: length(**SIZE, label="Width", help="w") = um(3),
         wellwidth: choice("1.05u", "1.5u", label="Well width", help="wellwidth") = "1.05u",
         diode_layer: boolean(label="Recognition layer", help="diode_layer") = True,
         cont_ring: choice("O", "U", "nil", label="Contacts", help="cont_ring") = "nil",
         pwell_w: length(min=0, label="PWell block width", help="pwell_w") = 0):
    """An NWell around a part of the substrate, on nBuLay below it: l by w
    outside, with contacts all around (O), on all sides but the upper (U) or
    none."""
    buried = um(0.4) if wellwidth == "1.05u" else um(0.88)      # nBuLay, in from the edge
    width = um(float(wellwidth[:-1]))
    outer = -width, -width, l - width, w - width
    inner = grown(outer, -width)
    if inner[0] >= inner[2] or inner[1] >= inner[3]:
        raise ValueError("nothing is left inside the well: make it larger")
    rect(c, "nBuLay", grown(outer, -buried))
    ring(c, "NWell", outer, width)
    if diode_layer:
        ring(c, ("Recog", "diode"), outer, width)
    if pwell_w:
        ring(c, ("PWell", "block"), grown(outer, pwell_w), pwell_w)
    activ = grown(outer, -NW_e)
    ring(c, "Activ", activ, width - 2 * NW_e)
    rect(c, ("Activ", "pin"), (activ[0], activ[1], -NW_e, activ[3]))
    c.text("TEXT", "isolbox", (0, -width // 2), width // 4)

    if cont_ring != "nil":
        strip = um(0.28)
        x1, y1, x2, y2 = grown(inner, width // 2 + um(0.015) + strip // 2)
        for x in x1, x2 - strip:
            contacts(c, (x, y1, x + strip, y2), um(0.06))
        for y in (y1, y2 - strip) if cont_ring == "O" else (y1,):
            contacts(c, (x1 + strip, y, x2 - strip, y + strip), um(0.12), um(0.06))
