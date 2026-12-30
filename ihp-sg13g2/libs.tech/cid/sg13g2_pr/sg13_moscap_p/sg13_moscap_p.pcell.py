from cid.layout import pcell, um

from sg13g2 import moscap


@pcell
def draw(c, w: moscap.WIDTH = um(1), l: moscap.LENGTH = um(1)):
    """The MOS capacitor on PMOS Activ in an NWell."""
    moscap.moscap(c, w, l, True)
