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
| `sg13g2_pr/` | one of them: IHP's devices, as parametric cells |
| `sg13g2_stdcell/`, `sg13g2_io/` | the others: the standard cells and the I/O cells, layouts made from the PDK's GDS |
| `make-libraries` | makes those two again |
| `vias.json` | its via library, loaded too but not listed to choose from |
| `sg13g2_vias/` | that library: `via`, which the technology names as its via |
| `python/` | what runs IHP's code for `sg13g2_pr/`'s cells |

## Devices

IHP's own parametric cells, every one KLayout has, named here as the models
are where there is one:

```python
cell.pcell("sg13g2_pr", "sg13_lv_nmos", w=um(4), l=um(0.13), ng="4")
```

| Cells | |
| --- | --- |
| `sg13_lv_nmos`, `sg13_lv_pmos`, `sg13_hv_nmos`, `sg13_hv_pmos` | MOS transistors |
| `rfnmos`, `rfpmos`, `rfnmosHV`, `rfpmosHV` | those for RF, wired and with a guard ring |
| `npn13G2`, `npn13G2l`, `npn13G2v`, `pnpMPA` | bipolar transistors |
| `rsil`, `rppd`, `rhigh` | resistors |
| `cap_cmim`, `cap_rfcmim`, `cap_cmomi`, `cap_cmomf` | MIM and MOM capacitors |
| `sg13_moscap_n`, `sg13_moscap_p`, `sg13_hv_svaricap` | MOS capacitors and varactor |
| `inductor2`, `inductor3` | inductors |
| `dantenna`, `dpantenna`, `schottky_nbl1`, `esd` | diodes and ESD devices |
| `ntap1`, `ptap1`, `guard_ring`, `isolbox` | well and substrate contacts, rings, the isolated well |
| `via_stack`, `bondpad`, `sealring`, `chipText`, `NoFillerStack` | the rest |

The code that draws them is the PDK's own, in
`libs.tech/klayout/python/sg13g2_pycell_lib`, run as it is: a change to it
there is a change here. `python/cni` is the API it is written in, as much of
it as it needs. The layouts are KLayout's shape for shape: 924 of them, each
parameter of each device over its range, were compared, and only the text
differs, below.

A cell's parameters are IHP's, by their names. Lengths are in picometres, as
`um()` makes them; what is text there, such as `ng` and `b`, is text here.

- **Nothing changes a parameter by itself.** KLayout corrects some before it
  draws, by the PDK's Tcl callbacks: a resistor's length worked out again
  from its resistance, an inductor's diameter raised to its least. Here what
  is asked for is drawn, or refused where IHP's code refuses it.
- **An inductor's `blockqrc` and `subE` are off if they are off.** KLayout's
  callbacks turn both on whatever they are given, so its inductors always
  have those layers.
- **A label is one line:** the inductors' and the seal ring's, of several in
  KLayout, have a space for each new line. No mask has them.

Change `python/`, or IHP's code, and cid must be started again; a cell's own
file is read again by itself.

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
| `least` | whether the bottom and top have their least area too, as they need where no wire makes them larger: on unless given |

Its middle is its origin. The cuts are the technology's cut rules', the
wider spacing in large arrays included, and each layer goes as far past
them on every side as IHP asks of a line's end. A metal between two others
always has its least area. A contact to `Activ` has no implant or well of
its own.

Draw > Automatic Via places one where layers overlap, with as many cuts as
fit there: the cell's `fit`, which starts at Metal1 or above.
