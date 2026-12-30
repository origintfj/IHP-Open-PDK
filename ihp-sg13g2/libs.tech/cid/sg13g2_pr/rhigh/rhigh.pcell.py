from cid.layout import integer, length, pcell, um

from sg13g2 import resistors, rings


@pcell
def draw(c, w: length(min=um(0.5), label="Width", help="w") = um(0.5),
         l: length(min=um(0.96), label="Length", help="l, of each stripe") = um(0.96),
         b: integer(min=0, label="Bends", help="b") = 0,
         ps: length(min=um(0.18), label="Poly Space", help="ps, between its stripes") = um(0.18),
         NumberOfSegments: resistors.SEGMENTS = 1, SegmentConnection: resistors.CONNECTION = "Serial",
         SegmentSpacing: resistors.SPACING = um(2),
         guardRingType: rings.EITHER = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The high-ohmic poly resistor."""
    resistors.resistor(c, "rhigh", w, l, b, ps, NumberOfSegments, SegmentConnection, SegmentSpacing,
                       implants=("pSD", "nSD"), metal=um(0.05), sheet=1360, wider=um(-0.04), ends=80)
    rings.around(c, guardRingType, guardRingDistance)
