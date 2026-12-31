"""Checks the devices where compare.py can't, as they are not drawn as IHP's
on purpose: what the README says of each, there.

  cid -n -q check.py FOLDER

FOLDER is the one that has cid.init.py."""

import runpy
import sys

import cid.layout as L
import cid.technology as T
from cid.layout import um

folder = sys.argv[1]
runpy.run_path(folder + "/cid.init.py")

from sg13g2.rules import CUTS, GRID, METALS     # noqa: E402: cid.init.py says where they are
from sg13g2.shapes import row, spread           # noqa: E402

technology = T.read(folder + "/ihp-sg13g2.json")
LAYERS = [(layer["name"], layer["purpose"]) for layer in technology["layers"]]
top = L.Layout(technology).new_cell("sg13g2_pr", "checked")
failed = 0


def check(ok, what):
    global failed
    if not ok:
        failed += 1
        print("FAILED:", what)


def drawn(cell, **parameters):
    return top.pcell("sg13g2_pr", cell, **parameters)


def boxes(cell, layer):
    """Its rectangles, as (x1, y1, x2, y2)."""
    return [tuple(map(int, box)) for box in cell.rects(layer)]


def outlines(cell, layer):
    """Its polygons, as their vertices."""
    return [[tuple(map(int, p)) for p in v] for v in cell.polygons(layer)]


def refused(cell, **parameters):
    try:
        drawn(cell, **parameters)
    except ValueError:
        return
    check(False, f"{cell} {parameters}: not refused")


def joined(*layers):
    """The boxes of several layers, in groups of those that meet: every layer's
    with its own and the next one's."""
    groups = []
    for level, layer in enumerate(layers):
        for box in layer:
            meets = [g for g in groups if any(abs(level - k) <= 1 and _meet(box, other) for k, other in g)]
            groups = [g for g in groups if g not in meets] + [[(level, box), *(one for g in meets for one in g)]]
    return groups


def _meet(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


# A filled pad: its vias on the vias' layers, over its whole middle.
for shape in "octagon", "circle":
    ring, filled = (drawn("bondpad", shape=shape, bottomMetal="1", fill=fill) for fill in (False, True))
    check(not boxes(filled, "Activ"), f"bondpad: a filled {shape}'s vias on Activ")
    for cut in CUTS:
        near = [sum(max(map(abs, box)) < um(20) for box in boxes(cell, cut)) for cell in (ring, filled)]
        check(near[0] == 0 and near[1] > 0, f"bondpad: {near[1]} {cut} in the middle of a filled {shape}")
    pad, = outlines(filled, METALS[-1])
    for metal in METALS[:-1]:
        check(pad in outlines(filled, metal), f"bondpad: a filled {shape}'s {metal}")
    check(outlines(filled, "dfpad") == [pad], f"bondpad: the {shape}'s dfpad")
    free = drawn("bondpad", shape=shape, addFillerEx=True)
    check(all(outlines(free, (layer, "nofill")) for layer in ("Activ", "GatPoly", *METALS)),
          f"bondpad: a {shape}'s areas free of fill")

# The seal ring: the chip's area in its text, and its passivation whatever
# the boundary past it.
def passivation(boundary):
    return [[(x - boundary, y - boundary) for x, y in v]
            for v in outlines(drawn("sealring", edgeBox=boundary), "Passiv")]


text, = [text for text, *_ in drawn("sealring", l=um(950), w=um(1950), edgeBox=um(25)).texts("TEXT")]
check("x=1000.0 um ; y=2000.0 um" in text and text.endswith(" 2.0e+00 sq mm"), f"sealring: {text}")
check(passivation(0) == passivation(um(25)) == passivation(um(60)), "sealring: its passivation moves with its boundary")

# Resistors of several segments: each as one alone, and no two of their
# terminals joined but as they are asked to be.
for cell in "rppd", "rhigh":
    for bends in 2, 3, 4:
        one = {"w": um(0.5), "l": um(5), "b": bends, "ps": um(0.18)}
        by = um(6)
        alone, several = (drawn(cell, **one, NumberOfSegments=n, SegmentSpacing=by, SegmentConnection="None")
                          for n in (1, 3))
        for layer in "GatPoly", "PolyRes", "SalBlock", "EXTBlock", "pSD":
            want = {(x1 + i * by, y1, x2 + i * by, y2) for i in range(3) for x1, y1, x2, y2 in boxes(alone, layer)}
            check(want and set(boxes(several, layer)) == want, f"{cell} {one}: {layer} of its segments")
    for bends in 1, 3:
        for connection, nets in ("None", 6), ("Serial", 4), ("Parallel", 2):
            several = drawn(cell, l=um(5), b=bends, NumberOfSegments=3, SegmentSpacing=um(6),
                            SegmentConnection=connection)
            groups = joined(*(boxes(several, layer) for layer in ("Metal1", "Via1", "Metal2")))
            check(len(groups) == nets, f"{cell}, {bends} bends, {connection}: {len(groups)} nets, not {nets}")

# A narrow finger of an odd number of grid steps: contacts on every source
# and drain.
for cell in "sg13_lv_nmos", "sg13_lv_pmos":
    for finger in um(0.155), um(0.205), um(0.295):
        contacts = boxes(drawn(cell, w=3 * finger, ng=3), "Cont")
        check(len({x1 for x1, *_ in contacts}) == 4, f"{cell}, fingers of {finger / um(1):g} µm: {len(contacts)}")

# Sizes of an odd number of grid steps: every corner on the grid.
odd = um(3.055)
for cell, parameters in (("guard_ring", {"w": odd, "h": odd + GRID}),
                         ("guard_ring", {"type": "psub", "w": um(9.005), "h": odd}),
                         ("inductor2", {"w": um(2.005), "s": um(2.105), "d": um(60.005), "nr_r": 3}),
                         ("inductor3", {"w": um(2.005), "s": um(2.105), "d": um(60.005), "nr_r": 2})):
    device = drawn(cell, **parameters)
    points = [p for layer in LAYERS for v in boxes(device, layer) + sum(outlines(device, layer), []) for p in v]
    check(points and all(p % GRID == 0 for p in points), f"{cell} {parameters}: off the grid")

# Cuts that fit exactly are all there.
for place in spread, row:
    for n in range(1, 200):
        for size, space in (um(0.16), um(0.18)), (um(0.19), um(0.22)), (um(0.9), um(1.06)):
            check(len(place(GRID, GRID + n * (size + space) - space, size, space)) == n, f"{place.__name__}: {n} cuts")

# What cannot work.
refused("sg13_lv_nmos", w=um(1), ng=8)
refused("inductor2", d=um(10), nr_r=3)
refused("inductor3", d=um(80), nr_r=3)
refused("rppd", w=um(2), b=2)
refused("rppd", b=2, NumberOfSegments=2, SegmentSpacing=um(1))
refused("cap_cmomi", mmin=4, mmax=2)
refused("via_stack", b_layer="Metal3", t_layer="Metal2")
refused("bondpad", diameter=um(10), padType="probepad", passEncl=um(5))

print(f"what differs from IHP's checked, {failed} failed")
sys.exit(1 if failed else 0)
