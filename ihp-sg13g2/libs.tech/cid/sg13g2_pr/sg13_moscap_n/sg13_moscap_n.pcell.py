from cid.layout import pcell, um

from sg13g2 import moscap


@pcell
def draw(c, w: moscap.WIDTH = um(1), l: moscap.LENGTH = um(1)):
    """The MOS capacitor on NMOS Activ in the substrate."""
    moscap.moscap(c, w, l, False)
