from cid.layout import pcell, um

from sg13g2 import rings, taps

W, L = taps.sides(taps.DIODE)


@pcell
def draw(c, w: W = um(0.78), l: L = um(0.78), addRecLayer: taps.RECOGNITION = True,
         guardRingType: rings.PSUB = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The antenna diode of N+ Activ in the substrate."""
    taps.antenna(c, (0, 0, w, l), "dant", addRecLayer)
    rings.around(c, guardRingType, guardRingDistance)
