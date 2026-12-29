"""Polygons combined: those of two lists, on whole numbers, by or, and, xor
or not. A polygon is a list of (x, y); one with a hole has its outline go in
to it and back out along the same line.

Every edge is cut where another meets it, to the nearest whole point, until
none cross. Then each piece bounds the result if what is on its two sides
differs, and the pieces are joined end to end, the inside on their left.
"""

import numpy as np


def combine(a, b, inside):
    """The polygons where inside(in one of a, in one of b). Those of lists
    that lie apart, their boxes at most touching, stay as they are, as
    KLayout's do."""
    if not _overlap(a, b):
        return (a if inside(True, False) else []) + (b if inside(False, True) else [])
    edges = {}                          # each piece, its lower left end first: how often each of a and b goes along it
    for which, polygons in enumerate((a, b)):
        for polygon in polygons:
            for p, q in _edges(_counterclockwise(polygon)):
                _count(edges, p, q, which, 1)
    edges = _cut(edges)
    if not edges:
        return []
    return _holes_cut_in(_loops(_bounds(edges, inside)))


def _overlap(a, b):
    """Whether the boxes of a and b, lists of polygons, share an area."""
    if not a or not b:
        return False
    low, high = zip(*((np.min(points, 0), np.max(points, 0)) for points in map(np.concatenate, (a, b))))
    return bool((np.maximum(*low) < np.minimum(*high)).all())


def _edges(polygon):
    return [(p, q) for p, q in zip(polygon, polygon[1:] + polygon[:1]) if p != q]


def _area(polygon):
    """Twice it, above zero if counter-clockwise."""
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in _edges(polygon))


def _counterclockwise(polygon):
    return polygon if _area(polygon) > 0 else polygon[::-1]


def _count(edges, p, q, which, n):
    if q < p:
        p, q, n = q, p, -n
    edges.setdefault((p, q), [0, 0])[which] += n


def _cut(edges):
    """edges cut where they meet, until none do but at their ends."""
    while True:
        points = {p for edge in edges for p in edge} | _crossings(list(edges))
        xs = sorted(points)
        cut, now = False, {}
        starts = np.array([p[0] for p in xs])
        for (p, q), counts in edges.items():
            low, high = sorted((p[1], q[1]))
            near = xs[np.searchsorted(starts, p[0]):np.searchsorted(starts, q[0], "right")]
            on = [r for r in near if low <= r[1] <= high and r not in (p, q) and _passes(p, q, r)]
            way = q[0] - p[0], q[1] - p[1]
            on.sort(key=lambda r: (r[0] - p[0]) * way[0] + (r[1] - p[1]) * way[1])
            cut = cut or bool(on)
            for s, e in zip([p] + on, on + [q]):
                for which in (0, 1):
                    _count(now, s, e, which, counts[which])
        edges = now
        if not cut:
            return edges


def _passes(p, q, r):
    """Whether the edge p to q goes by r no further than half a unit away."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    return 2 * abs(dx * (r[1] - p[1]) - dy * (r[0] - p[0])) <= max(abs(dx), abs(dy))


def _crossings(edges):
    """Where edges cross, but at their ends, to the nearest whole points."""
    edges.sort()
    v = np.array(edges, np.int64).reshape(-1, 4)
    low, high = np.minimum(v[:, 1], v[:, 3]), np.maximum(v[:, 1], v[:, 3])
    found = set()
    for i, (x1, y1, x2, y2) in enumerate(v.tolist()):
        end = np.searchsorted(v[:, 0], x2, "right")
        w = v[i + 1:end][(low[i + 1:end] <= high[i]) & (high[i + 1:end] >= low[i])]
        dx, dy, ex, ey = x2 - x1, y2 - y1, w[:, 2] - w[:, 0], w[:, 3] - w[:, 1]
        s = dx * (w[:, 1] - y1) - dy * (w[:, 0] - x1)       # which side of this each one's ends are
        e = dx * (w[:, 3] - y1) - dy * (w[:, 2] - x1)
        t = ex * (y1 - w[:, 1]) - ey * (x1 - w[:, 0])       # and this one's, of each
        u = ex * (y2 - w[:, 1]) - ey * (x2 - w[:, 0])
        across = (np.sign(s) * np.sign(e) < 0) & (np.sign(t) * np.sign(u) < 0)
        for a, b in zip(t[across].tolist(), u[across].tolist()):
            found.add((_nearest(x1 * (a - b) + dx * a, a - b), _nearest(y1 * (a - b) + dy * a, a - b)))
    return found


def _nearest(n, d):
    """n / d to the nearest whole number, halves up."""
    return (2 * n + d) // (2 * d)


def _bounds(edges, inside):
    """The pieces that bound the result, each from its start to its end with
    the inside on its left."""
    v = np.array([p + q for p, q in edges], np.int64)
    n = np.array(list(edges.values()), np.int64)
    x1, y1, x2, y2 = v.T
    found = []
    for (p, q), own in edges.items():
        mx, my = p[0] + q[0], p[1] + q[1]                   # its middle, all doubled
        side = (x2 - x1) * (my - 2 * y1) - (y2 - y1) * (mx - 2 * x1)
        if p[0] != q[0]:                                    # what is over it is what goes left above it
            beyond = (2 * x1 <= mx) & (mx < 2 * x2) & (side < 0)
            left = -(beyond @ n)
            right = left - own
        else:                                               # what is right of it is what goes up there
            up = y2 > y1
            beyond = np.where(up, (2 * y1 <= my) & (my < 2 * y2) & (side > 0),
                              (2 * y2 <= my) & (my < 2 * y1) & (side < 0))
            right = (beyond * np.where(up, 1, -1)) @ n
            left = right + own
        ins = [inside(*(count > 0 for count in s)) for s in (left, right)]
        if ins[0] != ins[1]:
            found.append((p, q) if ins[0] else (q, p))
    return found


def _loops(pieces):
    """The pieces joined end to end: polygons, and holes, clockwise."""
    after = {}
    for p, q in pieces:
        after.setdefault(p, []).append(q)
    loops = []
    while after:
        start = next(iter(after))
        p, q = start, after[start].pop()
        loop = [p]
        while True:
            if not after[p]:
                del after[p]
            if q == start:
                break
            loop.append(q)
            ways = after[q]
            r = ways.pop(min(range(len(ways)), key=lambda i: _turn(p, q, ways[i])) if len(ways) > 1 else 0)
            p, q = q, r
        loops.append(_straightened(loop))
    return loops


def _turn(p, q, r):
    """How far left the way p, q, r turns at q, from -180 to 180 degrees."""
    ax, ay, bx, by = q[0] - p[0], q[1] - p[1], r[0] - q[0], r[1] - q[1]
    return float(np.arctan2(ax * by - ay * bx, ax * bx + ay * by))


def _straightened(loop):
    """loop without the points where it goes straight on."""
    return [q for p, q, r in zip(loop[-1:] + loop[:-1], loop, loop[1:] + loop[:1])
            if (q[0] - p[0]) * (r[1] - q[1]) != (q[1] - p[1]) * (r[0] - q[0])]


def _holes_cut_in(loops):
    """The polygons of loops, each hole joined to that around it by a line
    left from its highest point, the leftmost of those."""
    polygons = [loop for loop in loops if _area(loop) > 0]
    for hole in sorted((loop for loop in loops if _area(loop) < 0), key=min):
        x, y = start = max(hole, key=lambda p: (p[1], -p[0]))
        near = None
        for polygon in polygons:
            for i, (p, q) in enumerate(zip(polygon, polygon[1:] + polygon[:1])):
                if p[1] != q[1] and min(p[1], q[1]) <= y <= max(p[1], q[1]):
                    at = _nearest(p[0] * (q[1] - p[1]) + (q[0] - p[0]) * (y - p[1]), q[1] - p[1])
                    if at <= x and p[1] > q[1] and (near is None or at > near[0]):
                        near = at, polygon, i
        at, polygon, i = near
        k = hole.index(start)
        polygon[i + 1:i + 1] = [(at, y)] + hole[k:] + hole[:k] + [start, (at, y)]
    return polygons
