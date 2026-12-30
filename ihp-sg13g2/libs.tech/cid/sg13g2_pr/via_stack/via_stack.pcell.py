from cid.layout import choice, integer, pcell

from sg13g2 import rules as r

# The cuts under each metal: their size and spacing, and that of the columns
# of many; how far past them the layer below goes, and that at the end of a
# line; and the metal itself, the same.
CUTS = {"Metal1": ("Cont", r.Cnt_a, r.Cnt_b, r.Cnt_b1, r.Cnt_b1_nr, (r.Cnt_c, r.Cnt_c), (r.M1_c, r.M1_c1)),
        "Metal2": ("Via1", r.V1_a, r.V1_b, r.V1_b1, r.V1_b1_nr, (r.V1_c, r.V1_c1), (r.Mn_c, r.Mn_c1)),
        **{metal: (cut, r.Vn_a, r.Vn_b, r.Vn_b1, r.Vn_b1_nr, (r.Vn_c, r.Vn_c1), (r.Mn_c, r.Mn_c1))
           for metal, cut in (("Metal3", "Via2"), ("Metal4", "Via3"), ("Metal5", "Via4"))},
        "TopMetal1": ("TopVia1", r.TV1_a, r.TV1_b, r.TV1_b, 0, (r.TV1_c, r.TV1_c), (r.TV1_d, r.TV1_d)),
        "TopMetal2": ("TopVia2", r.TV2_a, r.TV2_b, r.TV2_b, 0, (r.TV2_c, r.TV2_c), (r.TV2_d, r.TV2_d))}
WIDTH = {"Activ": 0, "GatPoly": 0, "Metal1": r.M1_a, "TopMetal1": r.TM1_a, "TopMetal2": r.TM2_a}


@pcell
def draw(c, b_layer: choice("Activ", "GatPoly", *r.METALS[:-1], label="Bottom layer") = "Metal1",
         t_layer: choice(*r.METALS, label="Top layer") = "Metal2",
         vn_columns: integer(min=1, label="Columns", help="Of Cont and Via1 to Via4") = 2,
         vn_rows: integer(min=1, label="Rows", help="Of Cont and Via1 to Via4") = 2,
         vt1_columns: integer(min=1, label="TopVia1 columns") = 1, vt1_rows: integer(min=1, label="TopVia1 rows") = 1,
         vt2_columns: integer(min=1, label="TopVia2 columns") = 1, vt2_rows: integer(min=1, label="TopVia2 rows") = 1):
    """IHP's stack of vias, its middle at the origin: the metals go past the
    cuts as at the end of a line on two sides only."""
    first = r.METALS.index(b_layer) + 1 if b_layer in r.METALS else 0
    metals = r.METALS[first:r.METALS.index(t_layer) + 1]
    if not metals:
        raise ValueError(f"t_layer: {t_layer} is not above {b_layer}")

    counts = {"TopVia1": (vt1_columns, vt1_rows), "TopVia2": (vt2_columns, vt2_rows)}
    pad = 0, 0                              # half the width and height of the layer below the next cuts
    for below, metal in zip((b_layer, *metals), metals):
        cut, size, space, wide, many, under, over = CUTS[metal]
        nx, ny = counts.get(cut, (vn_columns, vn_rows))
        steps = size + (wide if min(nx, ny) > many else space), size + space
        half = tuple(((n - 1) * step + size) // 2 for n, step in zip((nx, ny), steps))
        for i in range(nx):
            for j in range(ny):
                x, y = i * steps[0] - half[0], j * steps[1] - half[1]
                c.rect(cut, (x, y), (x + size, y + size))
        _pad(c, below, map(max, pad, _past(below, half, under, nx < ny)))
        pad = _past(metal, half, over, nx < ny)
    _pad(c, metal, pad)


def _past(layer, half, past, tall):
    """Half the sides of a layer around cuts that reach so far."""
    side, end = past
    return tuple(max(h + p, WIDTH.get(layer, r.Mn_a) // 2)
                 for h, p in zip(half, (side, end) if tall else (end, side)))


def _pad(c, layer, half):
    x, y = half
    c.rect(layer, (-x, -y), (x, y))
