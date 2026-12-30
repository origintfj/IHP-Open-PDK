from cid.layout import integer, length, pcell, um

from sg13g2 import resistors, rings


@pcell
def draw(c, w: length(min=um(0.5), label="Width", help="w") = um(0.5),
         l: length(min=um(0.5), label="Length", help="l, of each stripe") = um(0.5),
         b: integer(min=0, label="Bends", help="b") = 0,
         ps: length(min=um(0.18), label="Poly Space", help="ps, between its stripes") = um(0.18),
         NumberOfSegments: resistors.SEGMENTS = 1, SegmentConnection: resistors.CONNECTION = "Serial",
         SegmentSpacing: resistors.SPACING = um(2),
         guardRingType: rings.EITHER = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The P+ poly resistor."""
    resistors.resistor(c, "rppd", w, l, b, ps, NumberOfSegments, SegmentConnection, SegmentSpacing,
                       implants=("pSD",), inside=um(0.02), metal=um(0.07), sheet=260,
                       wider=um(0.006), ends=35)
    rings.around(c, guardRingType, guardRingDistance)
