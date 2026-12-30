"""What the metal-oxide-metal capacitors share: the metals they are of, and
what marks them."""

from cid.layout import boolean, integer, length, um

from .rules import CUTS, METALS
from .shapes import rect

WIDTH = length(min=um(2), max=um(100), label="Width", help="w")
LENGTH = length(min=um(2), max=um(100), label="Length", help="l")
BOTTOM = integer(min=1, max=5, label="Bottom Metal", help="mmin")
TOP = integer(min=1, max=5, label="Top Metal", help="mmax")
BLOCK = boolean(label="Substrate Isolation", help="subblock")


def metals(bottom, top):
    """The metals from bottom to top, and the cuts between them."""
    if top < bottom:
        raise ValueError(f"the top metal, {top}, is below the bottom one, {bottom}")
    return METALS[bottom - 1:top], CUTS[bottom - 1:top - 1]


def mark(c, purpose, box, block):
    """Recog and what keeps other shapes out."""
    rect(c, ("Recog", purpose), box)
    rect(c, "NoMetFiller", box)
    if block:
        rect(c, ("PWell", "block"), box)
