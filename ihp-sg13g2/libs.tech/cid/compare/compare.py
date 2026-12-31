"""Compares what draw.py drew with IHP's cells, in KLayout:

  klayout -b -n sg13g2 -r compare.py -rd shapes=SHAPES

A layer is the same if both cover the same area, in however many shapes, and
have the same texts, in the same places and of the same heights to 1 nm,
justified and turned alike, however many of each. A text of several lines is
one line in cid."""

import json
import os
import sys

import pya

IHP = os.path.expandvars("$PDK_ROOT/$PDK/libs.tech/klayout/python")
sys.path[:0] = [IHP, IHP + "/pycell4klayout-api/source/python"]
import sg13g2_pycell_lib                    # noqa: E402,F401: IHP's library, SG13_dev


def drawn_by_ihp(cell, parameters):
    """IHP's cell, flat, in a layout of its own; None if KLayout can't draw it,
    which says why itself."""
    layout = pya.Layout()
    layout.technology_name = "sg13g2"
    layout.dbu = 0.001
    top = layout.create_cell("TOP")
    device = layout.create_cell(cell, "SG13_dev", parameters)
    if device is None or device.bbox().empty():
        return None
    top.insert(pya.DCellInstArray(device.cell_index(), pya.DTrans()))
    top.flatten(True)
    return layout, top


def text_of(s):
    """A text of IHP's as draw.py writes cid's, its anchor None if it says
    nothing of how it is justified."""
    t = s.text
    across = {pya.Text.HAlignLeft: "w", pya.Text.HAlignCenter: "", pya.Text.HAlignRight: "e"}.get(t.halign)
    up = {pya.Text.VAlignBottom: "s", pya.Text.VAlignCenter: "", pya.Text.VAlignTop: "n"}.get(t.valign)
    anchor = None if across is None or up is None else up + across or "c"
    return " ".join(t.string.split("\n")), t.x, t.y, t.size, anchor, f"R{t.trans.angle * 90}"


def alike(ihp, cid):
    return (ihp[0] == cid[0] and all(abs(a - b) <= 1 for a, b in zip(ihp[1:4], cid[1:4]))
            and ihp[4] in (None, cid[4]) and ihp[5] == cid[5])


def differences(layout, top, layer, within):
    """What differs on a layer, in words."""
    shapes = top.shapes(layout.layer(*layer["gds"]))
    ihp, cid = pya.Region(), pya.Region()
    for s in shapes.each():
        if not s.is_text():
            ihp.insert(s.polygon)
    for points in layer["polygons"]:
        cid.insert(pya.Polygon([pya.Point(*p) for p in points]))
    for points, width in layer["paths"]:
        cid.insert(pya.Path([pya.Point(*p) for p in points], width).polygon())
    apart = (ihp ^ cid).merged()
    if within:
        apart = apart.sized(-round(within * 500))
    if not apart.is_empty():
        yield f"{apart.count()} places, the first {apart[0].bbox().to_dtype(0.001)} µm"
    of_ihp = sorted({text_of(s) for s in shapes.each() if s.is_text()})
    of_cid = sorted(set(map(tuple, layer["texts"])))
    if len(of_ihp) != len(of_cid) or not all(map(alike, of_ihp, of_cid)):
        yield f"texts, IHP's {of_ihp[:3]} and cid's {of_cid[:3]}"


with open(shapes) as f:                     # noqa: F821: given by -rd
    jobs = json.load(f)
different = 0
for job in jobs:
    drawn = drawn_by_ihp(job["ihp"], job["ihp_parameters"])
    found = [f"  {layer['layer']}: {what}" for layer in job["shapes"]
             for what in differences(*drawn, layer, job.get("within", 0))] if drawn else ["  IHP's was not drawn"]
    if found:
        different += 1
        print(job["cell"], job["parameters"], *found, sep="\n")
print(f"{len(jobs)} layouts compared, {different} differ")
pya.Application.instance().exit(1 if different else 0)
