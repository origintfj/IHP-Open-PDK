"""Draws the devices of jobs.json for compare.py: all, or those of the cells
named.

  cid -n -q draw.py FOLDER SHAPES [CELL ...]

FOLDER is the one that has cid.init.py, and SHAPES the file written. Each
job is a cell with its parameters, and IHP's with the same ones as IHP has
them; it may say which layers aren't compared, as they are known to differ,
and how far apart, in µm, two edges may be. The README says why."""

import json
import runpy
import sys

import cid.layout as L
import cid.technology as T

NM = L.um(0.001)


def points(v):
    return [[int(p) // NM for p in xy] for xy in v]


folder, written, *cells = sys.argv[1:]
runpy.run_path(folder + "/cid.init.py")
with open(folder + "/compare/jobs.json") as f:
    jobs = [job for job in json.load(f) if not cells or job["cell"] in cells]
layout = L.Layout(T.read(folder + "/ihp-sg13g2.json"))
top = layout.new_cell("sg13g2_pr", "compared")
for job in jobs:
    drawn = top.pcell("sg13g2_pr", job["cell"], **job["parameters"])
    job["shapes"] = []
    for layer in layout.technology["layers"]:
        name = layer["name"], layer["purpose"]
        if "/".join(name) in job.get("not_compared", ()):
            continue
        shapes = {
            "polygons": [points([(x1, y1), (x1, y2), (x2, y2), (x2, y1)]) for x1, y1, x2, y2 in drawn.rects(name)]
                        + [points(v) for v in drawn.polygons(name)],
            "paths": [[points(v), int(width) // NM] for v, width, _ in drawn.paths(name)],
            "texts": [[text, *points([at])[0], int(height) // NM, anchor, orient]
                      for text, at, height, anchor, orient, _ in drawn.texts(name)]}
        job["shapes"].append({"layer": "/".join(name), "gds": layer["gds"], **shapes})
with open(written, "w") as f:
    json.dump(jobs, f)
