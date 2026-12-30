from cid.layout import integer, pcell, um

from sg13g2 import inductor, rings


@pcell
def draw(c, w: inductor.WIDTH = um(2), s: inductor.SPACE = um(2.1), d: inductor.DIAMETER = um(15.48),
         nr_r: integer(min=1, label="Turns", help="nr_r") = 1,
         blockqrc: inductor.UNEXTRACTED = True, subE: inductor.ETCHED = False,
         guardRingType: rings.EITHER = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """An inductor with two ends."""
    inductor.inductor(c, "inductor2", w, s, d, nr_r, not blockqrc, subE, guardRingType, guardRingDistance)
