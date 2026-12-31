"""What a stack of vias, from Activ or GatPoly up through the metals, is
drawn to: IHP's via_stack and cid's own via."""

from . import rules as r

CUT = dict(zip(r.METALS, ("Cont", *r.CUTS)))            # the cuts under each metal
# How far past them the layer below goes, and the metal itself: at a line's
# sides, and at its ends.
PAST = {"Metal1": ((r.Cnt_c, r.Cnt_c), (r.M1_c, r.M1_c1)),
        "Metal2": ((r.V1_c, r.V1_c1), (r.Mn_c, r.Mn_c1)),
        **dict.fromkeys(("Metal3", "Metal4", "Metal5"), ((r.Vn_c, r.Vn_c1), (r.Mn_c, r.Mn_c1))),
        "TopMetal1": ((r.TV1_c, r.TV1_c), (r.TV1_d, r.TV1_d)),
        "TopMetal2": ((r.TV2_c, r.TV2_c), (r.TV2_d, r.TV2_d))}
WIDTH = {"Metal1": r.M1_a, **dict.fromkeys(("Metal2", "Metal3", "Metal4", "Metal5"), r.Mn_a),
         "TopMetal1": r.TM1_a, "TopMetal2": r.TM2_a}


def joined(bottom, top):
    """The metals above bottom, up to top."""
    first = r.METALS.index(bottom) + 1 if bottom in r.METALS else 0
    metals = r.METALS[first:r.METALS.index(top) + 1]
    if not metals:
        raise ValueError(f"{top} is not above {bottom}")
    return metals
