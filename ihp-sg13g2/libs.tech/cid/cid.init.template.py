# A project's start-up file for cid. With the project's module loaded, copy it
# into the project folder, beside the modulefile, as cid.init.py:
#
#     cp $PDK_ROOT/$PDK/libs.tech/cid/cid.init.template.py cid.init.py
#
# cid runs ./cid.init.py from the folder it starts in, so start cid from the
# project folder.

import os
import runpy

import cid

project = os.path.dirname(os.path.abspath(__file__))

# The PDK's settings for cid: the technology layouts are drawn in, and the
# setup File > New Setup, and a new inspector window, start from, with the
# PDK's models and corners.
runpy.run_path(os.path.expandvars("$PDK_ROOT/$PDK/libs.tech/cid/cid.init.py"))

# For corners, parameters and libraries of the project's own, copy the PDK's
# cid.inspector.template.json, from the same folder, here, edit it, and:
# cid.inspector.template = os.path.join(project, "cid.inspector.template.json")

# Simulators and design tools (xschem) run from the project folder, as they
# would by hand, so they read its xschemrc (and .spiceinit, if it has one).
cid.inspector.workdir = project
