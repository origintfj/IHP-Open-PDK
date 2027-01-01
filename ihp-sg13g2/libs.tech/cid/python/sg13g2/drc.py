"""Verify > DRC and those after it in cid's layout windows: IHP's design rule
decks for KLayout, each with a form of its switches."""

import os

from cid import klayout
from cid.layout import boolean, choice, command, integer, string

DECKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 3, "klayout", "tech", "drc")

DEEP = "flat checks every shape as it lies; deep checks what is alike once, which is faster in a large layout"
VALUES = "a JSON file of the rules' values; empty for the PDK's"
MINIMUM = "only the foundry's minimum rules, for its precheck"


def _check(w, title, deck, switches):
    """The cell shown in w checked by one of the decks, by its path in theirs."""
    klayout.check(w, title, os.path.normpath(os.path.join(DECKS, deck)), switches,
                  input="input", topcell="topcell", report="report")


def _values(path):
    """The switch that names a file of the rules' values, if one is given."""
    return {"drc_json": os.path.abspath(os.path.expanduser(path))} if path else {}


@command("Verify", "DRC")
def main(w,
         mode: choice("flat", "deep", "tiling", label="Mode", help=f"{DEEP}; tiling checks tiles in parallel") = "flat",
         devices: boolean(label="Devices", help="wells, Activ, GatPoly, contacts and latch-up") = True,
         metals: boolean(label="Metals", help="metals, vias, passivation, pads and the seal ring") = True,
         forbidden: boolean(label="Forbidden layers") = True,
         pins: boolean(label="Pins") = True,
         grid: boolean(label="Grid") = True,
         angles: boolean(label="Angles") = True,
         recommended: boolean(label="Recommended rules") = True,
         minimum: boolean(label="Minimum rules only", help=MINIMUM) = False,
         tables: string(label="And tables", help="more of the deck's tables, those of a group not chosen, such as "
                                                 "metal1 via1") = "",
         threads: integer(1, label="Threads", help="for tiling") = os.cpu_count(),
         values: string(label="Rule values", help=VALUES) = ""):
    _check(w, "DRC", "ihp-sg13g2.drc",
           {"run_mode": mode, "no_feol": not devices, "no_beol": not metals, "no_forbidden": not forbidden,
            "no_pin": not pins, "no_offgrid": not grid, "no_angle": not angles,
            "no_recommended": not recommended, "precheck_drc": minimum, "tables": f"main {tables}".strip(),
            "threads": threads, **_values(values)})


@command("Verify", "DRC: Density")
def density(w, sanity: boolean(label="Boundary", help="also what is odd about the boundary that density is of") = False,
            minimum: boolean(label="Minimum rules only", help=MINIMUM) = False,
            threads: integer(1, label="Threads") = os.cpu_count(),
            values: string(label="Rule values", help=VALUES) = ""):
    _check(w, "DRC Density", "rule_decks/density.drc",
           {"density_sanity": sanity, "precheck_drc": minimum, "threads": threads, **_values(values)})


@command("Verify", "DRC: Antenna")
def antenna(w, mode: choice("flat", "deep", label="Mode", help=DEEP) = "flat",
            values: string(label="Rule values", help=VALUES) = ""):
    _check(w, "DRC Antenna", "rule_decks/antenna.drc", {"run_mode": mode, **_values(values)})


@command("Verify", "DRC: Extra Rules")
def extra(w, mode: choice("flat", "deep", label="Mode", help=DEEP) = "flat",
          filler: boolean(label="Filler") = True,
          latch_up: boolean(label="Latch-up") = True,
          recommended: boolean(label="Recommended rules") = True):
    _check(w, "DRC Extra Rules", "rule_decks/sg13g2_maximal.drc",
           {"run_mode": mode, "fillerRules": filler, "latchUpRules": latch_up,
            "no_recommended": not recommended})
