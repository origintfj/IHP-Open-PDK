from cid.layout import pcell, um
from sg13g2_npn import V, draw as npn, emitter_length, emitters


@pcell
def draw(c, nx: emitters(8) = 1, le: emitter_length(um(5)) = um(1)):
    """The high voltage NPN whose length may be chosen: nx emitters of 0.12 µm by le."""
    npn(c, nx, le, V)
