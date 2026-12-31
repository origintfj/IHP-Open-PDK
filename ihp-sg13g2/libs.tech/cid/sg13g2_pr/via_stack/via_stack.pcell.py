from cid.layout import choice, integer, pcell

from sg13g2 import rules as r
from sg13g2.shapes import row
from sg13g2.stacks import CUT, PAST, WIDTH, joined

# Each layer of cuts' size and spacing, and the columns' of more than so many
# rows and columns: the top metals' are no wider.
CUTS = {"Cont": (r.Cnt_a, r.Cnt_b, r.Cnt_b1, r.Cnt_b1_nr), "Via1": (r.V1_a, r.V1_b, r.V1_b1, r.V1_b1_nr),
        **dict.fromkeys(("Via2", "Via3", "Via4"), (r.Vn_a, r.Vn_b, r.Vn_b1, r.Vn_b1_nr)),
        "TopVia1": (r.TV1_a, r.TV1_b, r.TV1_b, 0), "TopVia2": (r.TV2_a, r.TV2_b, r.TV2_b, 0)}


@pcell
def draw(c, b_layer: choice("Activ", "GatPoly", *r.METALS[:-1], label="Bottom layer") = "Metal1",
         t_layer: choice(*r.METALS, label="Top layer") = "Metal2",
         vn_columns: integer(min=1, label="Columns", help="Of Cont and Via1 to Via4") = 2,
         vn_rows: integer(min=1, label="Rows", help="Of Cont and Via1 to Via4") = 2,
         vt1_columns: integer(min=1, label="TopVia1 columns") = 1, vt1_rows: integer(min=1, label="TopVia1 rows") = 1,
         vt2_columns: integer(min=1, label="TopVia2 columns") = 1, vt2_rows: integer(min=1, label="TopVia2 rows") = 1):
    """IHP's stack of vias, its middle at the origin: the metals go past the
    cuts as at the end of a line on two sides only, and only the columns of
    many are further apart."""
    metals = joined(b_layer, t_layer)
    counts = {"TopVia1": (vt1_columns, vt1_rows), "TopVia2": (vt2_columns, vt2_rows)}
    pad = 0, 0                              # half the width and height of the layer below the next cuts
    for below, metal in zip((b_layer, *metals), metals):
        cut, (under, over) = CUT[metal], PAST[metal]
        size, space, wide, many = CUTS[cut]
        nx, ny = counts.get(cut, (vn_columns, vn_rows))
        spaces = wide if min(nx, ny) > many else space, space
        half = tuple((n * (size + space) - space) // 2 for n, space in zip((nx, ny), spaces))
        xs, ys = (row(-h, h, size, space) for h, space in zip(half, spaces))
        for x in xs:
            for y in ys:
                c.rect(cut, (x, y), (x + size, y + size))
        _pad(c, below, map(max, pad, _past(below, half, under, nx < ny)))
        pad = _past(metal, half, over, nx < ny)
    _pad(c, metal, pad)


def _past(layer, half, past, tall):
    """Half the sides of a layer around cuts that reach so far."""
    side, end = past
    return tuple(max(h + p, WIDTH.get(layer, 0) // 2)
                 for h, p in zip(half, (side, end) if tall else (end, side)))


def _pad(c, layer, half):
    x, y = half
    c.rect(layer, (-x, -y), (x, y))
