from cid.layout import pcell, um
from sg13g2_moscap import LENGTH, WIDTH, draw as moscap


@pcell
def draw(c, w: WIDTH = um(1), l: LENGTH = um(1)):
    """The MOS capacitor of a gate, w by l, over N+ diffusion and the substrate."""
    moscap(c, w, l, pmos=False)
