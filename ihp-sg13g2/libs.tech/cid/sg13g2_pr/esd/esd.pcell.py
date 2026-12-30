from cid.layout import choice, pcell

from sg13g2 import esd


@pcell
def draw(c, model: choice(*esd.DRAWINGS, label="Model", help="model") = "diodevdd_2kv"):
    """An ESD diode to a supply, or a clamp between them."""
    esd.draw(c, model)
