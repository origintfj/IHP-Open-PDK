from cid.layout import integer, pcell, um

from sg13g2 import inductor, rings


@pcell
def draw(c, w: inductor.WIDTH = um(2), s: inductor.SPACE = um(2.1), d: inductor.DIAMETER = um(25.84),
         nr_r: integer(min=2, label="Turns", help="nr_r") = 2,
         blockqrc: inductor.UNEXTRACTED = True, subE: inductor.ETCHED = False,
         guardRingType: rings.EITHER = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """An inductor with two ends and one at the middle of its winding."""
    if nr_r % 2:
        raise ValueError("nr_r: the middle can only be reached with an even number of turns")
    inductor.inductor(c, "inductor3", w, s, d, nr_r, not blockqrc, subE, guardRingType, guardRingDistance, middle=True)
