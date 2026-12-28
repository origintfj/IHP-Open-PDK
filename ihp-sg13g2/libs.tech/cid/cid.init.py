# The PDK's start-up file for cid. A project's cid.init.py runs it; it starts
# as a copy of cid.init.template.py, beside this file.

import os

import cid

folder = os.path.dirname(os.path.abspath(__file__))

# The technology every layout is drawn in: layers, grid and cut rules.
cid.technology.load(os.path.join(folder, "ihp-sg13g2.json"))

# What a new inspector setup starts from: the PDK's models and corners.
cid.inspector.template = os.path.join(folder, "cid.inspector.template.json")
