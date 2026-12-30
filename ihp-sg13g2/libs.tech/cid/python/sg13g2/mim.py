"""What the MIM capacitors share."""

from cid.layout import um

from .shapes import value


def capacitance(w, l):
    """In F, as text."""
    a, b = (w + um(0.01)) / um(1), (l + um(0.01)) / um(1)
    return value(1.5e-15 * a * b + 40e-18 * 2 * (a + b))
