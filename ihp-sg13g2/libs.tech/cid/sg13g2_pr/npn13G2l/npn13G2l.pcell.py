from cid.layout import pcell, um
from sg13g2_npn import L, draw as npn, emitter_length, emitters


@pcell
def draw(c, nx: emitters(4) = 1, le: emitter_length(um(2.5)) = um(1)):
    """The high speed NPN whose length may be chosen: nx emitters of 0.07 µm by le."""
    npn(c, nx, le, L)
