"""IHP's own parametric cells, those KLayout has, as cid's: the PDK's code
for them (libs.tech/klayout/python/sg13g2_pycell_lib) is run as it is, on the
part of the API it is written in that is here in cni, and what it draws is
drawn into the cell. So they are the same layouts, shape for shape.

  cell = device("nmos")         a <cell>.pcell.py's one line

A cell's parameters are IHP's, those its layout is made from: a string that
is a number of µm or nm ('0.13u') is a length, and one of which only some
are allowed a choice.
"""

import importlib
import importlib.util
import os
import re
import sys
from importlib.machinery import FileFinder, SourceFileLoader
from inspect import Parameter, Signature

from cid.layout import boolean, choice, integer, length, pcell, real, string, um

import cni.dlo as dlo

_CODE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../klayout/python/sg13g2_pycell_lib")
_PACKAGE = "sg13g2_pycell_lib"
_UNIT = um(1) // dlo.PER_UM             # a database unit, as cid has it


class _Loader(SourceFileLoader):
    """A module of theirs, read as KLayout reads it: of what is between
    #ifdef KLAYOUT, #else and #endif, the first part."""

    def get_code(self, name):
        path = self.get_filename(name)
        kept, reading = [], True
        for line in self.get_data(path).decode().split("\n"):
            directive = re.match(r"#(ifdef|else|endif)\b", line)
            if directive:
                reading = directive[1] != "else"
            kept.append(line if reading and not directive else "")
        return compile("\n".join(kept), path, "exec")


class _Finder:
    @staticmethod
    def find_spec(name, path, target=None):
        if name.startswith(_PACKAGE + "."):
            return FileFinder(path[0], (_Loader, [".py"])).find_spec(name)


def _package():
    """Their package, but for its own code, which registers it with KLayout."""
    if _PACKAGE not in sys.modules:
        spec = importlib.util.spec_from_loader(_PACKAGE, None, is_package=True)
        spec.submodule_search_locations = [_CODE]
        sys.modules[_PACKAGE] = importlib.util.module_from_spec(spec)
        sys.meta_path.insert(0, _Finder)
        importlib.import_module(f"{_PACKAGE}.sg13_tech")        # it registers the technology


class _Specs(list):
    """What a cell says its parameters are: (name, default, label, constraint)."""

    def __init__(self, tech):
        self.tech = tech

    def __call__(self, name, default, label=None, constraint=None):
        self.append((name, default, label, constraint))


class _Asked(dict):
    """Parameters, and the names of those asked for."""

    def __init__(self, params):
        super().__init__(params)
        self.names = set()

    def __getitem__(self, name):
        self.names.add(name)
        return super().__getitem__(name)


def _is_length(default):
    return isinstance(default, str) and re.fullmatch(r"[0-9.]+[un]", default)


def _length(v):
    """v, a number of metres, as cid has it."""
    return um(v * 10 ** 6)


def _parameter(name, default, label, constraint):
    """One of theirs as one of cid's."""
    said = {"label": label, "help": name}
    if isinstance(constraint, dlo.ChoiceConstraint):
        kind = choice(*constraint, **said)
    elif isinstance(default, bool):
        kind = boolean(**said)
    elif isinstance(default, str) and not _is_length(default):
        kind = string(**said)
    else:
        low = high = None
        if isinstance(constraint, dlo.RangeConstraint) and constraint.action == dlo.REJECT:
            low, high = constraint.low, constraint.high
        if _is_length(default):
            default = _length(dlo.Numeric(default))
            low, high = (None if v is None else _length(v) for v in (low, high))
            kind = length(low, high, **said)
        else:
            kind = (integer if isinstance(default, int) else real)(low, high, **said)
    return Parameter(name, Parameter.KEYWORD_ONLY, default=default, annotation=kind)


def device(name):
    """The parametric cell of IHP's name."""
    _package()
    made = getattr(importlib.import_module(f"{_PACKAGE}.ihp.{name}_code"), name)
    tech = dlo.Tech.get("SG13_dev")
    specs = _Specs(tech)
    made.defineParamSpecs(specs)
    defaults = {spec[0]: spec[1] for spec in specs}
    asked = _Asked(defaults)
    made(tech).setupParams(asked)
    parameters = [_parameter(*spec) for spec in specs if spec[0] in asked.names]
    lengths = {p.name for p in parameters if isinstance(p.annotation, length)}

    def draw(c, **values):
        for k in lengths & values.keys():
            values[k] = f"{values[k] / um(1)}u"
        _into(c, made(tech).make({**defaults, **values}))

    draw.__name__ = name
    draw.__doc__ = made.__doc__
    draw.__signature__ = Signature([Parameter("c", Parameter.POSITIONAL_OR_KEYWORD), *parameters])
    return pcell(draw)


def _into(c, shapes):
    """shapes drawn into the cell c, each on the layer of its GDS numbers."""
    layers = {tuple(layer["gds"]): (layer["name"], layer["purpose"]) for layer in c.technology["layers"]}

    def pm(v):
        return dlo.units(v) * _UNIT

    for shape in shapes:
        number = shape.drawn.number
        if number not in layers:
            raise ValueError(f"the technology has no layer {shape.drawn.name} {shape.drawn.purposeName}, GDS {number}")
        layer, points = layers[number], [(pm(x), pm(y)) for x, y in shape.points]
        points = [p for i, p in enumerate(points) if not i or p != points[i - 1]]
        if isinstance(shape, dlo.Text):
            c.label(layer, shape.text.replace("\n", " "), points[0])       # cid's are of one line
        elif isinstance(shape, dlo.Path):
            c.path(layer, points, pm(shape.width))
        elif isinstance(shape, dlo.Rect):
            box = dlo.Box.of(points)
            if box.getWidth() and box.getHeight():
                c.rect(layer, points[0], points[2])
        else:
            c.polygon(layer, points)
