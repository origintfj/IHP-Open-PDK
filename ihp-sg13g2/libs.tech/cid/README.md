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
| `cid.init.py` | loads the technology and the PDK's libraries, and names the inspector's template |
| `ihp-sg13g2.json` | the technology: layers by KLayout's names, colours and stipples, the grid, the contact and via cut rules, and the via cell |
| `make-technology` | makes `ihp-sg13g2.json` again from the PDK's KLayout and magic files |
| `cid.inspector.template.json` | what a new inspector setup starts from: the models and corners, for ngspice and Xyce |
| `libraries.json` | the PDK's libraries, loaded as well as the project's own |
| `sg13g2_pr/` | one of them: devices as parametric cells, named as their models are |
| `sg13g2_stdcell/`, `sg13g2_io/` | the others: the standard cells and the I/O cells, layouts made from the PDK's GDS |
| `make-libraries` | makes those two again |
| `vias.json` | its via library, loaded too but not listed to choose from |
| `sg13g2_vias/` | that library: `via`, which the technology names as its via |
| `python/` | the code those cells share |

## Devices

Parametric cells, each named as its model is, and its parameters as
the model's are; lengths are in picometres, as `um()` makes them:

```python
cell.pcell("sg13g2_pr", "sg13_lv_nmos", w=um(4), l=um(0.13), ng=4)
```

| Cell | Parameters |
| --- | --- |
| `sg13_lv_nmos`, `sg13_lv_pmos`, `sg13_hv_nmos`, `sg13_hv_pmos` | `w` in all, `l`, `ng` fingers; `gate_contacts` at `"both"` ends of each gate, `"top"`, `"bottom"` or `"none"`; `gate_strap`, whether Metal1 joins the gates there |
| `rsil`, `rppd`, `rhigh` | `w`, `l` of each stripe on average, `b` bends, `ps` between stripes |
| `cap_cmim`, `sg13_moscap_n`, `sg13_moscap_p` | `w`, `l` |
| `sg13_hv_svaricap` | `w` 3.74 or 9.74 µm, `l` 0.3 or 0.8 µm, `nx` pairs of gates |
| `npn13G2` | `nx` emitters |
| `npn13G2l`, `npn13G2v` | `nx` emitters, `le` long |
| `pnpMPA` | `w`, `l` of the emitter |
| `dantenna`, `dpantenna` | `w`, `l` |
| `schottky_nbl1` | `nx` by `ny` anodes |
| `ntap1`, `ptap1` | `w`, `l`: the N well's contact and the substrate's |
| `isolbox` | `w`, `l`, `ring_width` 1.05 or 1.5 µm, `ring_contacts` |

They are drawn as the PDK's KLayout cells are, and were compared with
them, layer by layer. Both of the PDK's DRC decks, the main one and the
extra rules, find nothing wrong within one, but for LU.b in `dantenna`,
which wants a substrate contact near it, and its LVS deck finds the same
device in each. They differ in this:

- Contacts are in the middle of what they fill, so there may be a few more
  or fewer.
- The ends of a resistor of two bends or more are always past its bends,
  the stripes between shorter for it.
- `dantenna` and `dpantenna` have Metal1 past their contacts' ends, as
  M1.c1 asks.
- `isolbox`'s contacts and Metal1 are in the middle of its ring.
- They have no pins, and labels only where DRC or LVS knows a device by one.

The MOS transistors have contacts and Metal1, and no vias, guard rings,
substrate or well ties. A drain or source of a narrow one has less Metal1
than its least area (M1.d) until it is wired. Change `python/` and cid must
be started again; a cell's own file is read again by itself.

Of the PDK's KLayout cells, there are not yet: the RF transistors and
MIM capacitor, the MOM capacitors, the inductors, the ESD devices, the guard
ring, the bond pad, the seal ring and the chip's text.

## Standard and I/O cells

Every cell of the PDK's `sg13g2_stdcell` and `sg13g2_io` GDS files, by its
name there, and those it places:

```python
cell.place("sg13g2_stdcell", "sg13g2_inv_1")
```

Their shapes are the GDS's, so a pin is a shape on a layer's `pin` purpose
and a label. A label's size, which GDS only draws it by, is not kept.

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
