from cid.layout import pcell, um
from sg13g2_parts import METAL_END, rect
from sg13g2_resistors import BENDS, SPACE, WIDTH, draw as resistor, stripe


@pcell
def draw(c, w: WIDTH = um(0.5), l: stripe(um(0.5)) = um(0.5), b: BENDS = 0, ps: SPACE = um(0.18)):
    """The silicided poly resistor, of 7 ohms a square: b + 1 stripes, w by l."""
    for box in resistor(c, w, l, b, ps, um(0.12), METAL_END)[0]:            # Rsil.b
        rect(c, "RES", box)
