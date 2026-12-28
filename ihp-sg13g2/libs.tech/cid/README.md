# cid

The PDK's files for cid, its layout, simulation and waveform tool. A
project uses them by running `cid.init.py` from its own, which starts as a
copy of the template here. In the project folder, with its module loaded:

```bash
cp $PDK_ROOT/$PDK/libs.tech/cid/cid.init.template.py cid.init.py
```

| File | What |
| --- | --- |
| `cid.init.template.py` | a project's `cid.init.py`, to copy: runs the one here, then sets what is the project's own |
| `cid.init.py` | loads the technology, and names the inspector's template |
| `ihp-sg13g2.json` | the technology: layers by KLayout's names, colours and stipples, the grid, and the contact and via cut rules |
| `make-technology` | makes `ihp-sg13g2.json` again from the PDK's KLayout and magic files |
| `cid.inspector.template.json` | what a new inspector setup starts from: the models and corners, for ngspice and Xyce |
