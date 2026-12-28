# cid

The PDK's files for cid, its layout, simulation and waveform tool. A
project uses them by running `cid.init.py` from its own:

```python
import os
import runpy

runpy.run_path(os.path.expandvars("$PDK_ROOT/$PDK/libs.tech/cid/cid.init.py"))
```

| File | What |
| --- | --- |
| `cid.init.py` | loads the technology and the PDK's library, and names the inspector's template |
| `ihp-sg13g2.json` | the technology: layers by KLayout's names, colours and stipples, the grid, the contact and via cut rules, and the via cell |
| `make-technology` | makes `ihp-sg13g2.json` again from the PDK's KLayout and magic files |
| `cid.inspector.template.json` | what a new inspector setup starts from: the models and corners, for ngspice and Xyce |
| `libraries.json` | the PDK's library, loaded as well as the project's own |
| `sg13g2_pr/` | that library: devices as parametric cells, named as their models are |
| `vias.json` | its via library, loaded too but not listed to choose from |
| `sg13g2_vias/` | that library: `via`, which the technology names as its via |
| `python/` | the code those cells share |

## Devices

`sg13_lv_nmos`, `sg13_lv_pmos`, `sg13_hv_nmos` and `sg13_hv_pmos` so far:

```python
cell.pcell("sg13g2_pr", "sg13_lv_nmos", w=um(4), l=um(0.13), ng=4)
```

| Parameter | |
| --- | --- |
| `w`, `l` | the width in all, as the model takes it, and the length |
| `ng` | how many fingers `w` is in |
| `gate_contacts` | `"both"` ends of each gate, `"top"`, `"bottom"` or `"none"` |
| `gate_strap` | whether Metal1 joins the gates at their contacts |

They have contacts and Metal1, and no vias, guard rings, substrate or
well ties. A drain or source of a narrow transistor has less Metal1 than
its least area (M1.d) until it is wired. Change `python/` and cid must be
started again; a cell's own file is read again by itself.

## Vias

Draw > Via in a layout window places `via`, a stack of contacts and vias
from one layer to another:

```python
cell.pcell("sg13g2_vias", "via", bottom="Metal1", top="Metal3", rows=2, cols=2)
```

| Parameter | |
| --- | --- |
| `bottom`, `top` | the layers joined: `Activ`, `GatPoly` or a metal, up to a metal |
| `rows`, `cols` | the cuts between each layer and the next |

Its middle is its origin. The cuts are the technology's cut rules', the
wider spacing in large arrays included, and each layer goes as far past
them on every side as IHP asks of a line's end. A metal between two others
has its least area; the bottom and top have it once wired. A contact to
`Activ` has no implant or well of its own.
