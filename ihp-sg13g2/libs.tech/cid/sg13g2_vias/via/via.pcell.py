from cid.layout import boolean, choice, integer, pcell, um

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
# A square of the least area, M1.d, M2.d and so on, and Act.d: a pad's that
# no wire makes larger. The top metals' width is enough, and GatPoly's pad.
SQUARE = {"Activ": um(0.35), "Metal1": um(0.3), "Metal2": um(0.38), "Metal3": um(0.38), "Metal4": um(0.38),
          "Metal5": um(0.38)}
MOST = 100_000                                              # cuts in a layer that fit() makes, at most


def _span(rule, n, spacing):
    """How far n cuts reach, the spacing apart."""
    return n * rule["size"] + (n - 1) * spacing


def _spacing(rule, rows, cols):
    """The cuts' spacing: the larger, if so many need a large area."""
    large = rule["large"]
    least = min(_span(rule, n, rule["spacing"]) + 2 * rule["border"] for n in (rows, cols))
    return large["spacing"] if large and least >= large["from"] else rule["spacing"]


def _joined(bottom, top):
    """The metals above bottom, up to top."""
    first = METALS.index(bottom) + 1 if bottom in METALS else 0
    joined = METALS[first:METALS.index(top) + 1]
    if not joined:
        raise ValueError(f"top: {top} is not above {bottom}")
    return joined


def _rules(technology):
    return {rule["layer"]: rule for rule in technology["cuts"]}


def _pads(rules, bottom, top, rows, cols, least):
    """Each layer's width and height."""
    joined = _joined(bottom, top)
    pads = dict.fromkeys((bottom, *joined), (0, 0))
    for below, metal in zip((bottom, *joined), joined):
        cut, under, over = CUTS[metal]
        spacing = _spacing(rules[cut], rows, cols)
        for layer, past in (below, under), (metal, over):
            pads[layer] = tuple(max(was, _span(rules[cut], n, spacing) + 2 * past)
                                for was, n in zip(pads[layer], (cols, rows)))
    for layer, sides in pads.items():
        w, h = (max(side, WIDTH.get(layer, 0)) for side in sides)
        square = SQUARE.get(layer, 0) if least or layer not in (bottom, top) else 0
        pads[layer] = (w, h) if w * h >= square * square else (max(w, square), max(h, square))
    return pads


def fit(technology, width, height, *, bottom: choice(*METALS[:-1]), top):
    """The most cuts whose pads are no larger than width by height, but at
    least one; and pads of the least area only if they are larger anyway: in
    a wire at each end, those need none. Where so many must be further
    apart, and fewer are left that need not be, a few more might fit nearer
    together: it does not look for those. An automatic via starts on a metal:
    a device has its contacts already."""
    rules, cuts = _rules(technology), [CUTS[metal] for metal in _joined(bottom, top)]

    def most(length):
        return max(1, min((length - 2 * max(under, over) + spacing[cut]) // (rules[cut]["size"] + spacing[cut])
                          for cut, under, over in cuts))

    rows = cols = 1
    for _ in range(2):                                      # again, as far apart as so many must be
        spacing = {cut: _spacing(rules[cut], rows, cols) for cut, _, _ in cuts}
        rows, cols = most(height), most(width)
    if rows * cols > MOST:
        raise ValueError(f"{rows} x {cols} cuts would fit, more than {MOST}")
    inside = all(w <= width and h <= height for w, h in _pads(rules, bottom, top, rows, cols, False).values())
    return {"rows": rows, "cols": cols, "least": not inside}


@pcell(kind="Vias", fit=fit)
def draw(c, bottom: choice("Activ", "GatPoly", *METALS[:-1], label="Bottom layer") = "Metal1",
         top: choice(*METALS, label="Top layer") = "Metal2",
         rows: integer(min=1, label="Rows", help="Of cuts, in each layer of them") = 1,
         cols: integer(min=1, label="Columns", help="Of cuts, in each layer of them") = 1,
         least: boolean(label="Least area", help="The bottom and top layers of their least area too, for "
                                                 "where no wire makes them larger") = True):
    """A stack of vias from bottom to top, rows by cols of cuts between
    each layer and the next, its middle at the origin."""
    rules = _rules(c.technology)

    def middle(layer, x, y, w, h):
        c.rect(layer, (x - w // 2, y - h // 2), (x + w // 2, y + h // 2))

    for metal in _joined(bottom, top):
        cut, _, _ = CUTS[metal]
        size, spacing = rules[cut]["size"], _spacing(rules[cut], rows, cols)
        w, h = (_span(rules[cut], n, spacing) for n in (cols, rows))
        for row in range(rows):
            for col in range(cols):
                x, y = (n * (size + spacing) - (across - size) // 2 for n, across in ((col, w), (row, h)))
                middle(cut, x, y, size, size)
    for layer, (w, h) in _pads(rules, bottom, top, rows, cols, least).items():
        middle(layer, 0, 0, w, h)
