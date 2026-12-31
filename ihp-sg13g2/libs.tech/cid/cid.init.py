# The PDK's start-up file for cid. A project's cid.init.py runs it:
#
#     import os, runpy
#     runpy.run_path(os.path.expandvars("$PDK_ROOT/$PDK/libs.tech/cid/cid.init.py"))

import os
import sys

import cid

folder = os.path.dirname(os.path.abspath(__file__))

# The technology every layout is drawn in: layers, grid and cut rules.
cid.technology.load(os.path.join(folder, "ihp-sg13g2.json"))

# What a new inspector setup starts from: the PDK's models and corners.
cid.inspector.template = os.path.join(folder, "cid.inspector.template.json")

# The PDK's own libraries: its devices, parametric cells, which share the code
# in python; its standard cells; and its I/O cells.
sys.path.append(os.path.join(folder, "python"))
cid.libraries.load(os.path.join(folder, "libraries.json"))

# Its vias, which the technology names: placed by Draw > Via, so not listed
# with the libraries to choose from.
cid.libraries.load(os.path.join(folder, "vias.json"))

# Its design rule checks, in the layout windows' Verify menu.
import sg13g2.drc
