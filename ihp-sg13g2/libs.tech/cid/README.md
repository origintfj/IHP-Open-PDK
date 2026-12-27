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
| `cid.init.py` | loads the technology, and names the inspector's template |
| `ihp-sg13g2.json` | the technology: layers by KLayout's names, colours and stipples, the grid, and the contact and via cut rules |
| `make-technology` | makes `ihp-sg13g2.json` again from the PDK's KLayout and magic files |
| `cid.inspector.template.json` | what a new inspector setup starts from: the models and corners, for ngspice and Xyce |
