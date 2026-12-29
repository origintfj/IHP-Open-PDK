from cid.layout import pcell, um
from sg13g2_parts import METAL_END
from sg13g2_resistors import BENDS, SPACE, WIDTH, high_ohmic, stripe


@pcell
def draw(c, w: WIDTH = um(0.5), l: stripe(um(0.96)) = um(0.96), b: BENDS = 0, ps: SPACE = um(0.18)):
    """The high-ohmic poly resistor, of 1360 ohms a square: b + 1 stripes, w by l."""
    high_ohmic(c, w, l, b, ps, METAL_END, ["pSD", "nSD"])
