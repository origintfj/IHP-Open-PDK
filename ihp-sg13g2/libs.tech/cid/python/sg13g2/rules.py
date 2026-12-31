"""The layout rules that several devices are drawn to, by the names they have
in IHP's document (SG13G2_os_layout_rules.pdf). All are lengths but those in _nr,
and the areas, which say so."""

from cid.layout import um

GRID = um(0.005)
METALS = "Metal1", "Metal2", "Metal3", "Metal4", "Metal5", "TopMetal1", "TopMetal2"
CUTS = "Via1", "Via2", "Via3", "Via4", "TopVia1", "TopVia2"         # each on the metal of its place

NW_c = um(0.31)             # NWell past P+ Activ
NW_c1 = um(0.62)            # and that in thick gate oxide
NW_e = um(0.24)             # NWell past an NWell tie
NBL_a = um(1)               # nBuLay's width
TGO_a = um(0.27)            # ThickGateOx past Activ
TGO_c = um(0.34)            # and past GatPoly over Activ
Act_b = um(0.21)            # Activ to Activ
Act_d = um(0.122) * um(1)   # Activ's area
Gat_b = um(0.18)            # GatPoly to GatPoly
Gat_c = um(0.18)            # GatPoly past Activ
Gat_d = um(0.07)            # GatPoly to Activ
pSD_b = um(0.31)            # pSD to pSD
pSD_c = um(0.18)            # pSD past P+ Activ in NWell
pSD_c1 = um(0.03)           # and that in PWell
pSD_i = um(0.3)             # pSD past a gate
pSD_i1 = um(0.4)            # and one in thick gate oxide
Cnt_a = um(0.16)            # Cont's width and height
Cnt_b = um(0.18)            # Cont to Cont
Cnt_b1 = um(0.2)            # and that in an array of more than
Cnt_b1_nr = 4               # so many rows and columns, less one
Cnt_c = um(0.07)            # Activ past Cont
Cnt_d = um(0.07)            # GatPoly past Cont
Cnt_e = um(0.14)            # Cont on GatPoly to Activ
Cnt_f = um(0.11)            # Cont on Activ to GatPoly
M1_a = um(0.16)             # Metal1's width
M1_b = um(0.18)             # and to Metal1
M1_c = 0                    # Metal1 past Cont
M1_c1 = um(0.05)            # and that at the end of a line
M1_d = um(0.09) * um(1)     # Metal1's area
M1_e = um(0.22)             # Metal1 to a wide line of it
M1_f = um(0.6)              # and to one of 10 µm
EXTB_b = um(0.31)           # EXTBlock to EXTBlock
Sal_c = um(0.2)             # SalBlock past the GatPoly it blocks
Sal_d = um(0.2)             # and to other GatPoly
V1_a = um(0.19)             # Via1's width and height
V1_b = um(0.22)             # Via1 to Via1
V1_b1 = um(0.29)            # and that in a large array
V1_b1_nr = 3                # of more than so many rows and columns
V1_c = um(0.01)             # Metal1 past Via1
V1_c1 = um(0.05)            # and that at the end of a line
Mn_a = um(0.2)              # Metal2's to Metal5's width
Mn_b = um(0.21)             # and to each other
Mn_c = um(0.005)            # and past the via below
Mn_c1 = um(0.05)            # and that at the end of a line
Mn_d = um(0.144) * um(1)    # and area
Vn_a = um(0.19)             # Via2's to Via4's width and height
Vn_b = um(0.22)             # and to each other
Vn_b1 = um(0.29)            # and that in a large array
Vn_b1_nr = 3                # of more than so many rows and columns
Vn_c = um(0.005)            # the metal below past them
Vn_c1 = um(0.05)            # and that at the end of a line
TV1_a = um(0.42)            # TopVia1's and Vmim's width and height
TV1_b = um(0.42)            # and to each other
TV1_c = um(0.1)             # Metal5 past them
TV1_d = um(0.42)            # TopMetal1 past them
TM1_a = um(1.64)            # TopMetal1's width
TV2_a = um(0.9)             # TopVia2's width and height
TV2_b = um(1.06)            # and to each other
TV2_c = um(0.5)             # TopMetal1 past them
TV2_d = um(0.5)             # TopMetal2 past them
TM2_a = um(2)               # TopMetal2's width
Mim_c = um(0.6)             # Metal5 past MIM
Mim_d = um(0.36)            # MIM past Vmim
