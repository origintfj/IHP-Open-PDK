"""What IHP's parametric cells draw with: shapes, in µm, which belong to the
cell being made, a DloGen, from when they are made until they are destroyed.

A shape's place is kept as it is worked out, and is whole database units, nm,
only once drawn, or combined with another."""

import copy
import json
import math
import os
import re
import sys
from abc import abstractmethod
from enum import Enum, auto
from typing import *

from .region import combine
from .tech import Tech

PER_UM = 1000                           # a database unit is 1 nm
INT_MAX = sys.maxsize
INT_MIN = -sys.maxsize - 1
REJECT, ACCEPT, USE_DEFAULT = 1, 2, 3   # what is done with a parameter out of its range


def units(v):
    """v, µm, in whole database units, halves away from 0."""
    return int(math.copysign(math.floor(abs(v * PER_UM) + 0.5), v))


class Numeric(float):
    """A number, or one written with a unit's prefix: '0.13u'."""

    _POWER = {"%": -2, "c": -2, **{c: (i - 8) * 3 for i, c in enumerate("yzafpnum KMGTPEZY")}, "k": 3}

    def __new__(cls, value):
        if isinstance(value, str):
            m = re.fullmatch(r"([0-9.+\-e]+)([yzafpnumc%kKMGTPEZY])?(\S*)?", value)
            if not m:
                raise ValueError(f"not a number: {value!r}")
            value = float(m[1]) * 10 ** cls._POWER[m[2]] if m[2] else float(m[1])
        return super().__new__(cls, value)


class ulist(list):
    """A list; ulist[Rect] says what of."""


class ChoiceConstraint(list):
    def __init__(self, choices, action=REJECT):
        super().__init__(choices)


class RangeConstraint:
    def __init__(self, low, high, resolution=None, action=REJECT):
        self.low, self.high, self.resolution, self.action = low, high, resolution, action


class _Names(Enum):
    """Names, each only itself."""


SignalType = _Names("SignalType", "SIGNAL POWER GROUND CLOCK")
TermType = _Names("TermType", "INPUT OUTPUT INPUT_OUTPUT")
PathStyle = _Names("PathStyle", "TRUNCATE EXTEND ROUND")
Font = _Names("Font", "EURO_STYLE GOTHIC MATH ROMAN SCRIPT STICK SWEDISH MILSPEC")
Location = _Names("Location", "LOWER_LEFT CENTER_LEFT UPPER_LEFT LOWER_CENTER CENTER_CENTER UPPER_CENTER "
                              "LOWER_RIGHT CENTER_RIGHT UPPER_RIGHT")


class Orientation(Enum):
    """(a, b, c, d): (x, y) goes to (a x + b y, c x + d y)."""

    R0 = 1, 0, 0, 1
    R90 = 0, -1, 1, 0
    R180 = -1, 0, 0, -1
    R270 = 0, 1, -1, 0
    MY = -1, 0, 0, 1
    MX = 1, 0, 0, -1
    MYR90 = 0, -1, -1, 0
    MXR90 = 0, 1, 1, 0


class Transform:
    def __init__(self, x, y, orientation=Orientation.R0, mag=1.0):
        self.x, self.y, self.orientation, self.mag = x, y, orientation, mag

    def of(self, x, y):
        a, b, c, d = self.orientation.value
        return (a * x + b * y) * self.mag + self.x, (c * x + d * y) * self.mag + self.y


class Point:
    def __init__(self, x=0, y=0):
        self.x, self.y = float(x), float(y)

    def __eq__(self, other):
        return isinstance(other, Point) and abs(self.x - other.x) < 1e-5 and abs(self.y - other.y) < 1e-5

    __hash__ = None

    def getX(self):
        return self.x

    def getY(self):
        return self.y

    @staticmethod
    def areColinearPoints(p, q, r):
        return (p.x == q.x == r.x and p.y == q.y == r.y or
                p.x * (q.y - r.y) + q.x * (r.y - p.y) + r.x * (p.y - q.y) == 0)


class PointList(list):
    def compress(self):
        """The points without those repeated, or between two in line."""
        if len(self) < 3:
            return self
        if self[0] == self[-1]:
            return [self[0]]
        found = [self[0]]
        for p, after in zip(self[1:], self[2:]):
            if not (p == found[-1] or Point.areColinearPoints(found[-1], p, after)):
                found.append(p)
        return found + [self[-1]]

    def containsPoint(self, point):
        """Whether point is in the polygon they are."""
        inside = False
        for p, q in zip(self, self[1:] + self[:1]):
            if min(p.y, q.y) < point.y <= max(p.y, q.y) and point.x <= max(p.x, q.x):
                if p.x == q.x or point.x <= (point.y - p.y) * (q.x - p.x) / (q.y - p.y) + p.x:
                    inside = not inside
        return inside


class Box:
    def __init__(self, left=INT_MAX, bottom=INT_MAX, right=INT_MIN, top=INT_MIN):
        if isinstance(left, Point):
            left, bottom, right, top = left.x, left.y, bottom.x, bottom.y
        if (left, bottom, right, top) != (INT_MAX, INT_MAX, INT_MIN, INT_MIN):      # the one of nothing
            left, right = sorted((left, right))
            bottom, top = sorted((bottom, top))
        self.left, self.bottom, self.right, self.top = left, bottom, right, top

    @classmethod
    def of(cls, points):
        xs, ys = zip(*points)
        return cls(min(xs), min(ys), max(xs), max(ys))

    def fix(self):
        return self

    def expand(self, by):
        """Itself, by further out on every side."""
        self.left, self.bottom, self.right, self.top = self.left - by, self.bottom - by, self.right + by, self.top + by
        return self

    def lowerLeft(self):
        return Point(self.left, self.bottom)

    def upperRight(self):
        return Point(self.right, self.top)

    def getCenter(self):
        return Point(self.getCenterX(), self.getCenterY())

    getCenterX = lambda self: self.left + (self.right - self.left) / 2      # reckoned as KLayout does,
    getCenterY = lambda self: self.bottom + (self.top - self.bottom) / 2    # to be rounded as it is
    getLeft = lambda self: self.left
    getBottom = lambda self: self.bottom
    getRight = lambda self: self.right
    getTop = lambda self: self.top

    def getWidth(self):
        return self.right - self.left

    def getHeight(self):
        return self.top - self.bottom

    @property
    def corners(self):
        return [(self.left, self.bottom), (self.right, self.bottom), (self.right, self.top), (self.left, self.top)]


class Layer:
    """One of the technology's, by its name and purpose; number, its GDS
    layer and datatype."""

    def __init__(self, name, purpose="drawing"):
        self.name, self.purposeName = name, purpose
        self.number = DloGen.current.tech.stream_layers()[name if purpose is None else f"{name}.{purpose}"]

    def getLayerName(self):
        return self.name

    def getPurposeName(self):
        return self.purposeName

    def getLayerNumber(self):
        return self.number

    def getGridResolution(self):
        return DloGen.current.tech.getGridResolution()


class ShapeFilter:
    """Every shape."""


class _Combined:
    """What can be combined with another: a shape, or a Grouping."""

    def fgOr(self, other, layer):
        return fgOr(self, other, layer)

    def fgAnd(self, other, layer):
        return fgAnd(self, other, layer)

    def fgXor(self, other, layer):
        return fgXor(self, other, layer)

    def fgNot(self, other, layer):
        return fgNot(self, other, layer)


class Pin:
    """What says that shapes are one: nothing is drawn for it."""

    def addShape(self, shape):
        pass


class Shape(_Combined):
    """points, µm, on a layer. One given another layer stays drawn on its
    own, but a clone of it is on the other."""

    base = col = emi = False            # whose contact the bipolar transistors say it is

    def __init__(self, layer, points):
        self.layer = self.drawn = layer
        self.points = points
        self._add()

    def _add(self):
        DloGen.current.shapes[id(self)] = self

    def destroy(self):
        DloGen.current.shapes.pop(id(self), None)

    def clone(self):
        shape = copy.deepcopy(self)
        shape.drawn = shape.layer
        shape._add()
        return shape

    def moveBy(self, dx, dy):
        self.transform(Transform(dx, dy))

    def transform(self, transform):
        self.points = [transform.of(x, y) for x, y in self.points]
        self.destroy()                  # and last again
        self._add()

    def getLayer(self):
        return self.layer

    def getNet(self):
        return None

    def getPin(self):
        return None

    def getPoints(self):
        return PointList(Point(x, y) for x, y in self.points)

    def getBBox(self, filter=None):
        """Its box, if it is on the layer filter, or any."""
        return Box.of(self.outline()) if not isinstance(filter, Layer) or filter.name == self.layer.name else Box()

    @property
    def bbox(self):
        return self.getBBox()

    def outline(self):
        return self.points

    def polygons(self):
        """What it covers, in database units."""
        return [[(units(x), units(y)) for x, y in self.outline()]]


class Rect(Shape):
    def __init__(self, layer, box):
        super().__init__(layer, box.corners)

    left = property(lambda self: self.bbox.left)
    bottom = property(lambda self: self.bbox.bottom)
    right = property(lambda self: self.bbox.right)
    top = property(lambda self: self.bbox.top)

    def fgSize(self, filter, size, layer, grid=0):
        return Rect(layer, self.bbox.expand(size))


class Polygon(Shape):
    def __init__(self, layer, points):
        super().__init__(layer, [(p.x, p.y) for p in points])


class Path(Shape):
    def __init__(self, layer, width, points, style=PathStyle.TRUNCATE):
        self.width = width
        super().__init__(layer, [(p.x, p.y) for p in points])

    def outline(self):
        """Its two sides, each corner where they meet."""
        ways = []
        for (x1, y1), (x2, y2) in zip(self.points, self.points[1:]):
            length = math.hypot(x2 - x1, y2 - y1)
            ways.append(((y1 - y2) / length, (x2 - x1) / length))
        left, right = [], []
        for (x, y), (ax, ay), (bx, by) in zip(self.points, ways[:1] + ways, ways + ways[-1:]):
            out = self.width / 2 / (1 + ax * bx + ay * by)
            dx, dy = (ax + bx) * out, (ay + by) * out
            left.append((x + dx, y + dy))
            right.append((x - dx, y - dy))
        return left + right[::-1]


class Ellipse(Shape):
    """That in a box, as polygon of 64 points."""

    def __init__(self, layer, box):
        super().__init__(layer, self._around(box, 64))

    @staticmethod
    def _around(box, n):
        x, y, rx, ry = box.getCenterX(), box.getCenterY(), box.getWidth() / 2, box.getHeight() / 2
        ways = [2 * math.pi * i / n for i in range(n)]
        return [(x - rx * math.sin(a), y - ry * math.cos(a)) for a in ways]

    @classmethod
    def genPolygonPoints(cls, box, n, grid):
        """One of n points, to the nearest of grid, µm."""
        by = max(units(grid), 1)

        def near(v):
            v = units(v)
            return int(math.copysign((abs(v) + by // 2) // by * by, v)) / PER_UM

        return PointList(Point(near(x), near(y)) for x, y in cls._around(box, n))


class Text(Shape):
    """A label; its alignment, turn and height are not kept, as they change
    only how it looks."""

    def __init__(self, layer, text, origin, height):
        self.text = text
        super().__init__(layer, [(origin.x, origin.y)])

    def getText(self):
        return self.text

    def polygons(self):
        return []

    def setAlignment(self, location):
        pass

    def setOrientation(self, orientation):
        pass

    def setDrafting(self, drafting):
        pass


class Grouping(_Combined):
    """Shapes taken as one."""

    def __init__(self, name="", components=()):
        self.name = name
        self._shapes = []
        self.add(components)

    def __iter__(self):
        return iter(self._shapes)

    def __getitem__(self, i):
        return self._shapes[i]

    def add(self, shapes):
        self._shapes += components(shapes)

    def getComps(self):
        return self._shapes

    def getComp(self, i):
        return self._shapes[i]

    def destroy(self):
        for shape in self._shapes:
            shape.destroy()
        self._shapes = []

    def moveBy(self, dx, dy):
        for shape in self._shapes:
            shape.moveBy(dx, dy)

    def transform(self, transform):
        for shape in self._shapes:
            shape.transform(transform)

    def getBBox(self, filter=None):
        points = [p for shape in self._shapes if not isinstance(filter, Layer) or filter.name == shape.layer.name
                  for polygon in shape.polygons() for p in polygon]
        return Box.of([(x / PER_UM, y / PER_UM) for x, y in points]) if points else Box()

    @property
    def bbox(self):
        return self.getBBox()


def components(shapes):
    """The shapes of a shape, a Grouping, or a list of them."""
    if isinstance(shapes, Shape):
        return [shapes]
    return [shape for s in shapes for shape in components(s)]


def _combined(name, inside):
    def function(a, b, layer):
        """Polygons on layer: one shape, or list of them, combined with another."""
        found = combine(*([p for shape in components(s) for p in shape.polygons()] for s in (a, b)), inside)
        return Grouping(name, [Polygon(layer, [Point(x / PER_UM, y / PER_UM) for x, y in p]) for p in found])

    function.__name__ = name
    return function


fgOr = _combined("fgOr", lambda a, b: a or b)
fgAnd = _combined("fgAnd", lambda a, b: a and b)
fgXor = _combined("fgXor", lambda a, b: a != b)
fgNot = _combined("fgNot", lambda a, b: a and not b)


class DloGen:
    """A parametric cell. It says its parameters in defineParamSpecs, takes
    them in setupParams, and draws in genLayout."""

    current = None                      # the one being made: what shapes are added to, and layers are of

    def __init__(self, tech):
        self.tech = tech
        self.props = {}
        self.shapes = {}

    def make(self, params):
        """What it draws for params: its shapes."""
        DloGen.current = self
        try:
            self.setupParams(params)
            self.genLayout()
        finally:
            DloGen.current = None
        return list(self.shapes.values())

    def getShapes(self):
        return list(self.shapes.values())

    def addPin(self, name, term, box, layer):
        return Pin()
