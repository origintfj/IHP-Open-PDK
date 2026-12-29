from cid.layout import pcell, um
from sg13g2_resistors import BENDS, SPACE, WIDTH, high_ohmic, stripe


@pcell
def draw(c, w: WIDTH = um(0.5), l: stripe(um(0.5)) = um(0.5), b: BENDS = 0, ps: SPACE = um(0.18)):
    """The P+ poly resistor without silicide, of 260 ohms a square: b + 1 stripes, w by l."""
    high_ohmic(c, w, l, b, ps, um(0.07), ["pSD"])
