from cid.layout import length, pcell, um

from sg13g2 import resistors, rings


@pcell
def draw(c, w: length(min=um(0.5), label="Width", help="w") = um(0.5),
         l: length(min=um(0.5), label="Length", help="l") = um(0.5),
         NumberOfSegments: resistors.SEGMENTS = 1, SegmentConnection: resistors.CONNECTION = "Serial",
         SegmentSpacing: resistors.SPACING = um(2),
         guardRingType: rings.EITHER = "none", guardRingDistance: rings.DISTANCE = um(1)):
    """The silicided poly resistor."""
    resistors.silicided(c, w, l, NumberOfSegments, SegmentConnection, SegmentSpacing)
    rings.around(c, guardRingType, guardRingDistance)
