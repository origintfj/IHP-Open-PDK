from cid.layout import length, pcell, um
from sg13g2_parts import grown, rect

# IHP's rules (SG13G2_os_layout_rules.pdf), by its names for them.
LEAST = um(1.14)                        # MIM.a
PLATE = um(0.6)                         # MIM.c: Metal5 round MIM
CUT = um(0.42)                          # TV1.a, Vmim's too
CUT_SPACE = um(0.84)                    # wider than TV1.b's 0.42
CUT_EDGE = um(0.36)                     # MIM.d: MIM round Vmim
TOP = um(0.42)                          # TV1.d: TopMetal1 round Vmim
TOP_LEAST = um(1.64)                    # TM1.a


@pcell
def draw(c, w: length(min=LEAST, label="Width", help="w") = um(6.99),
         l: length(min=LEAST, label="Length", help="l") = um(6.99)):
    """The MIM capacitor, of 1.5 fF/µm²: MIM, w by l, over Metal5 and under TopMetal1."""
    grid = c.technology["grid"]
    rect(c, "MIM", (0, 0, w, l))
    rect(c, "Metal5", grown((0, 0, w, l), PLATE))

    def cuts(length):
        """Where they start along a side, as many as fit, in its middle."""
        pitch = CUT + CUT_SPACE
        n = (length - 2 * CUT_EDGE + CUT_SPACE) // pitch
        first = (length - n * pitch + CUT_SPACE) // 2 // grid * grid
        return [first + i * pitch for i in range(n)]

    across, up = cuts(w), cuts(l)
    for x in across:
        for y in up:
            rect(c, "Vmim", (x, y, x + CUT, y + CUT))
    cut = across[0], up[0], across[-1] + CUT, up[-1] + CUT

    def past(a, b):
        return max(TOP, (TOP_LEAST - (b - a)) // 2)

    rect(c, "TopMetal1", grown(cut, past(cut[0], cut[2]), past(cut[1], cut[3])))
