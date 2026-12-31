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
| `ihp-sg13g2.json` | the technology: layers by KLayout's names, colours and stipples, their minimum widths, the grid, the contact and via cut rules, and the via cell |
| `make-technology` | makes `ihp-sg13g2.json` again from the PDK's KLayout and magic files |
| `minimum_widths.py` | the part of that which gives the layers their minimum widths |
| `cid.inspector.template.json` | what a new inspector setup starts from: the models and corners, for ngspice and Xyce |
| `libraries.json` | the PDK's libraries, loaded as well as the project's own |
| `sg13g2_pr/` | one of them: IHP's devices, as parametric cells |
| `sg13g2_stdcell/`, `sg13g2_io/` | the others: the standard cells and the I/O cells, layouts made from the PDK's GDS |
| `make-libraries` | makes those two again |
| `vias.json` | its via library, loaded too but not listed to choose from |
| `sg13g2_vias/` | that library: `via`, which the technology names as its via |
| `python/sg13g2/` | what the devices in `sg13g2_pr/` share: the layout rules by IHP's names for them, rows of cuts, stacks of metals and vias, rings, and the families such as MOS transistors and resistors |
| `python/sg13g2/drc.py` | the layout window's Verify menu: IHP's design rule decks for KLayout |
| `compare-ihp`, `compare/` | compares the devices with IHP's own, drawn by KLayout |

## Devices

Every parametric cell the PDK has for KLayout, written for cid, and named
here as the models are where there is one:

```python
cell.pcell("sg13g2_pr", "sg13_lv_nmos", w=um(4), l=um(0.13), ng=4)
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
| `guard_ring_box`, `guard_ring_path` | cid's own: the ring as cid's Rectangle and Path tools draw it |
| `via_stack`, `bondpad`, `sealring`, `chipText`, `NoFillerStack` | the rest |

Each covers the same area as IHP's on every layer, and has the same texts;
it may do it in fewer shapes, such as one ring where IHP's is four boxes. To
check, after a change here or in the PDK:

```sh
$PDK_ROOT/$PDK/libs.tech/cid/compare-ihp                  # every device
$PDK_ROOT/$PDK/libs.tech/cid/compare-ihp rsil rppd        # or these
```

It draws the 517 layouts in `compare/jobs.json` both ways, each parameter of
each device over its range, and KLayout compares them layer by layer. What is
[not as IHP's](#where-they-differ-from-ihps) it checks too, by `compare/check.py`.

The four MOS transistors can have contacts to their gates, which IHP's have
not: `gate_contacts` is `"none"`, `"top"`, `"bottom"` or `"both"`, the ends of
each gate that have them, and `gate_strap` whether Metal1 joins the gates there.

A cell's parameters have IHP's names. Lengths are in picometres, as `um()`
makes them, numbers are numbers and yes or no is `True` or `False`, where
IHP has text for some. Those that only show something worked out, such as a
resistance, and those that do nothing are left out. **Nothing changes a
parameter by itself:** what is asked for is drawn, or refused with the reason.

### Where they differ from IHP's

On purpose, as IHP's are wrong there:

- **`bondpad`:** the vias of a filled octagon or circle are vias, where IHP
  draws them on `Activ`. A circle has its `dfpad`, its areas free of fill on
  every metal and, if filled, its lower metals.
- **`sealring`:** its text's area is in mm², where IHP's is 10⁶ too small,
  and has no version of the PDK. A boundary wider than the ring leaves the
  passivation's corners in the ring.
- **`rppd`, `rhigh`:** where bends are pushed together (`ps` small), every
  segment of several has the length asked for and its notches filled, where
  IHP has only the first right.
- **MOS transistors:** a finger under 0.3 µm wide of an odd number of grid
  steps has its source and drain contacts, where IHP's has none.
- **`rppd`, `rhigh`** with an odd number of bends, several in series or in
  parallel: the links join one's minus to the next's plus, or the pluses in
  Metal1 and the minuses in Metal2, where IHP's cross the other end's
  contacts and short the resistors.
- **`guard_ring`, `inductor2`, `inductor3`:** one with a size or a space of an
  odd number of grid steps is on the grid.
- **Contacts and vias** that fit exactly are all there, where IHP's sums lose
  one to rounding now and then.

Refused, as IHP's draws something that cannot work: fingers narrower than a
transistor's rules, an inductor smaller than its turns need, an odd number of
turns in `inductor3`, resistors too short for their bends or for the next
segment, a `cap_cmomi` or
`via_stack` whose bottom metal is above its top, a bond pad with no opening,
sizes under the least that a device's form gives.

Drawn as IHP's, though doubtful:

- `cap_cmomf`: next to the PLUS side the first finger is PLUS too on metals
  with upright fingers.

A cell's own file is read again by itself after a change. After one in
`python/`, cid must be started again.

## Design rule checks

The Verify menu of a layout window runs IHP's own decks, in
`libs.tech/klayout/tech/drc`, with the KLayout on your path. That has to be a
version the decks work with, which the PDK's `versions.txt` names: 0.28, as some
systems have, fails. Each has a form of its deck's switches, and lists what it
finds in the errors panel:

| Verify | |
| --- | --- |
| DRC | the main rules, by group: devices, metals, forbidden layers, pins, grid, angles, recommended rules |
| DRC: Density | how much of the chip each layer covers |
| DRC: Antenna | the metal joined to a gate against the gate's area |
| DRC: Extra Rules | more rules, for filler, latch-up and others, that IHP says are not verified |

They run flat unless the form says deep, but for the density, which IHP's deck
always checks deep. From Python:

```python
w.command("Verify", "DRC", mode="deep", recommended=False)
```

## Standard and I/O cells

Every cell of the PDK's `sg13g2_stdcell` and `sg13g2_io` GDS files, by its
name there, and those it places:

```python
cell.place("sg13g2_stdcell", "sg13g2_inv_1")
```

Their shapes are the GDS's, so a pin is a shape on a layer's `pin` purpose
and a text.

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
| `bottom_pad`, `top_pad` | the shape of the bottom layer, and of the top one and those between: `square`, or long, `across` or `up`, and as narrow as may be |

Its middle is its origin. The cuts are the technology's cut rules', the
wider spacing in large arrays included. A square pad goes as far past them
on every side as IHP asks of a line's end; a long one does at its two ends,
and at its sides only as far as IHP asks there. A metal between two others
always has its least area. A contact to `Activ` has no implant or well of
its own.

Draw > Automatic Via places one where layers overlap, with as many cuts as
fit there: the cell's `fit`, which starts at Metal1 or above. Each pad goes
the way its own metal does, long where a square one would go past the metal
that is there, or take fewer cuts.
