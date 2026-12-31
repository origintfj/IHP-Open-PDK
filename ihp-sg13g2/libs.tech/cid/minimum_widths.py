"""Gives the technology's layers their minimum widths, IHP's rules by the
names its KLayout cells have for them, which make-technology runs.

  cid -n -q minimum_widths.py TECHNOLOGY RULES

TECHNOLOGY is cid's technology file, printed again with them; RULES,
KLayout's sg13g2_tech.json."""

import json
import sys

import cid.technology as T
from cid.layout import um

RULES = {
    "Activ": "Act_a", "GatPoly": "Gat_a", "NWell": "NW_a", "nBuLay": "NBL_a", "pSD": "pSD_a",
    "ThickGateOx": "TGO_a", "EXTBlock": "EXTB_a", "SalBlock": "Sal_a", "Cont": "Cnt_a",
    "Metal1": "M1_a", "Metal2": "Mn_a", "Metal3": "Mn_a", "Metal4": "Mn_a", "Metal5": "Mn_a",
    "Via1": "V1_a", "Via2": "Vn_a", "Via3": "Vn_a", "Via4": "Vn_a",
    "TopVia1": "TV1_a", "TopMetal1": "TM1_a", "TopVia2": "TV2_a", "TopMetal2": "TM2_a", "BackMetal1": "BM1_a",
    "Passiv": "Pas_a", "BackPassiv": "BPas_a", "LBE": "LBE_a", "MIM": "Mim_a"}

technology = T.read(sys.argv[1])
with open(sys.argv[2]) as f:
    rules = json.load(f)["techParams"]
layers = {(layer["name"], layer["purpose"]): layer for layer in technology["layers"]}
for name, rule in RULES.items():
    layers[name, "drawing"]["minimum_width"] = um(rules[rule])
sys.stdout.write(T.dump(technology))
