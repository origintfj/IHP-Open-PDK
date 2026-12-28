from cid.layout import choice, integer, pcell, um

METALS = ("Metal1", "Metal2", "Metal3", "Metal4", "Metal5", "TopMetal1", "TopMetal2")

# The cuts under each metal, and how far past them the layer below goes,
# and the metal itself: IHP's rules (SG13G2_os_layout_rules.pdf), those for
# the ends of a line on every side, so that it may be met from any.
CUTS = {"Metal1": ("Cont", um(0.07), um(0.05)),             # Cnt.c, Cnt.d; M1.c1
        "Metal2": ("Via1", um(0.05), um(0.05)),             # V1.c1; M2.c1
        "Metal3": ("Via2", um(0.05), um(0.05)),             # and so on up
        "Metal4": ("Via3", um(0.05), um(0.05)),
        "Metal5": ("Via4", um(0.05), um(0.05)),
        "TopMetal1": ("TopVia1", um(0.1), um(0.42)),        # TV1.c; TV1.d
        "TopMetal2": ("TopVia2", um(0.5), um(0.5))}         # TV2.c; TV2.d
WIDTH = {"TopMetal1": um(1.64), "TopMetal2": um(2)}         # TM1.a, TM2.a; the others' pads are wide enough
# A square of the least area, for a metal between two others, which no wire
# makes larger: M1.d, M2.d and so on. The top metal's width is enough.
SQUARE = {"Metal1": um(0.3), "Metal2": um(0.38), "Metal3": um(0.38), "Metal4": um(0.38), "Metal5": um(0.38)}


def _span(rule, n, spacing):
    """How far n cuts reach, the spacing apart."""
    return n * rule["size"] + (n - 1) * spacing


def _spacing(rule, rows, cols):
    """The cuts' spacing: the larger, if so many need a large area."""
    large = rule["large"]
    least = min(_span(rule, n, rule["spacing"]) + 2 * rule["border"] for n in (rows, cols))
    return large["spacing"] if large and least >= large["from"] else rule["spacing"]


@pcell(kind="Vias")
def draw(c, bottom: choice("Activ", "GatPoly", *METALS[:-1], label="Bottom layer") = "Metal1",
         top: choice(*METALS, label="Top layer") = "Metal2",
         rows: integer(min=1, label="Rows", help="Of cuts, in each layer of them") = 1,
         cols: integer(min=1, label="Columns", help="Of cuts, in each layer of them") = 1):
    """A stack of vias from bottom to top, rows by cols of cuts between
    each layer and the next, its middle at the origin."""
    first = METALS.index(bottom) + 1 if bottom in METALS else 0
    joined = METALS[first:METALS.index(top) + 1]
    if not joined:
        raise ValueError(f"top: {top} is not above {bottom}")
    rules = {rule["layer"]: rule for rule in c.technology["cuts"]}
    pads = dict.fromkeys((bottom, *joined), (0, 0))         # each layer's width and height

    def pad(layer, w, h):
        pads[layer] = max(w, pads[layer][0]), max(h, pads[layer][1])

    def middle(layer, x, y, w, h):
        c.rect(layer, (x - w // 2, y - h // 2), (x + w // 2, y + h // 2))

    below = bottom
    for metal in joined:
        cut, under, over = CUTS[metal]
        rule = rules[cut]
        size, spacing = rule["size"], _spacing(rule, rows, cols)
        w, h = _span(rule, cols, spacing), _span(rule, rows, spacing)
        for row in range(rows):
            for col in range(cols):
                middle(cut, col * (size + spacing) - (w - size) // 2, row * (size + spacing) - (h - size) // 2, size, size)
        pad(below, w + 2 * under, h + 2 * under)
        pad(metal, w + 2 * over, h + 2 * over)
        below = metal
    for layer, (w, h) in pads.items():
        w, h = (max(side, WIDTH.get(layer, 0)) for side in (w, h))
        least = SQUARE.get(layer, 0) if layer not in (bottom, top) else 0
        if w * h < least * least:
            w, h = max(w, least), max(h, least)
        middle(layer, 0, 0, w, h)
