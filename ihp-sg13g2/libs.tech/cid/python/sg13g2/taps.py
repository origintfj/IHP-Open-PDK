"""A rectangle of Activ with contacts: the ties to a well and to the substrate,
and the antenna diodes."""

from cid.layout import boolean, length, um

from .rules import M1_c1
from .shapes import array, grown, middle, rect

TIE = {"min": um(0.78), "max": um(10000)}
DIODE = {"min": um(0.48), "max": um(1000)}
RECOGNITION = boolean(label="Recognition Layer", help="addRecLayer")


def sides(limits):
    """The width and the length, kept to these."""
    return length(**limits, label="Width", help="w"), length(**limits, label="Length", help="l")


def tie(c, box, name, layer):
    """The Activ and its contacts, and the name of what it ties, there and on
    that one's layer."""
    rect(c, "Activ", box)
    metal = array(c, box)
    rect(c, "Metal1", grown(metal, 0, M1_c1))
    x = middle(box)[0]
    for on in "TEXT", layer:
        c.text(on, name, (x, um(0.01)), um(0.15))
    return metal


def antenna(c, box, name, recognition):
    rect(c, "Activ", box)
    rect(c, "Metal1", array(c, box))
    if recognition:
        rect(c, ("Recog", "diode"), grown(box, um(0.02)))
    c.text("TEXT", name, middle(box), um(0.2))
