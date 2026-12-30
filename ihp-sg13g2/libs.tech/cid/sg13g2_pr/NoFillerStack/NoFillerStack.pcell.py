from cid.layout import boolean, length, pcell, um


@pcell
def draw(c, w: length(min=um(0.01), label="Width", help="w") = um(10), l: length(min=um(0.01), label="Length", help="l") = um(10),
         noAct: boolean(label="No Activ fill") = True, noGP: boolean(label="No GatPoly fill") = True,
         noM1: boolean(label="No Metal1 fill") = True, noM2: boolean(label="No Metal2 fill") = True,
         noM3: boolean(label="No Metal3 fill") = True, noM4: boolean(label="No Metal4 fill") = True,
         noM5: boolean(label="No Metal5 fill") = True, noTM1: boolean(label="No TopMetal1 fill") = True,
         noTM2: boolean(label="No TopMetal2 fill") = True):
    """An area that is to stay free of fill."""
    for layer, free in (("Activ", noAct), ("GatPoly", noGP), ("Metal1", noM1), ("Metal2", noM2), ("Metal3", noM3),
                        ("Metal4", noM4), ("Metal5", noM5), ("TopMetal1", noTM1), ("TopMetal2", noTM2)):
        if free:
            c.rect((layer, "nofill"), (0, 0), (w, l))
