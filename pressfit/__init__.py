"""pressfit: ISO 286 limits and fits, table-verified, zero dependencies.

>>> from pressfit import fit
>>> f = fit("25 H7/g6")
>>> f.kind
'clearance'
>>> f.clearance_um
(7, 41)
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .tables import GRADES, SHAFT_LETTERS, it_value, shaft_deviation

__version__ = "0.1.0"
__all__ = ["fit", "FitResult", "__version__"]

_SPEC = re.compile(
    r"^\s*(?:(?P<size>\d+(?:\.\d+)?)\s+)?"
    r"H(?P<hole_grade>\d+)\s*/\s*(?P<shaft>[a-z]{1,2})(?P<shaft_grade>\d+)\s*$")

# Plain-language meaning of the ISO/ANSI preferred hole-basis fits.
_MEANINGS = {
    ("11", "c11"): "loose running fit: wide clearance for dirt, heat, and sloppy alignment",
    ("9", "d9"): "free running fit: large clearance for high speeds and journal bearings",
    ("8", "f7"): "close running fit: steady running with moderate clearance",
    ("7", "g6"): "sliding fit: moves freely by hand, locates closely",
    ("7", "h6"): "locational clearance fit: snug assembly by hand, free to turn",
    ("7", "k6"): "locational transition fit: accurate location, light tap to assemble",
    ("7", "n6"): "locational transition fit: tighter location, press to assemble",
    ("7", "p6"): "locational interference fit: rigid location, arbor press",
    ("7", "s6"): "medium drive fit: permanent assembly on ordinary steel sections",
    ("7", "u6"): "force fit: permanent, for parts that must never move",
}


@dataclass(frozen=True)
class FitResult:
    """Limits for one hole-basis fit at one nominal size. All um values are
    deviations from the nominal size; mm values are absolute limits."""

    spec: str
    size_mm: float
    hole_es_um: int
    hole_ei_um: int
    shaft_es_um: float
    shaft_ei_um: float
    kind: str          # 'clearance', 'transition', or 'interference'
    meaning: str

    @property
    def hole_limits_mm(self) -> tuple[float, float]:
        return (round(self.size_mm + self.hole_ei_um / 1000, 4),
                round(self.size_mm + self.hole_es_um / 1000, 4))

    @property
    def shaft_limits_mm(self) -> tuple[float, float]:
        return (round(self.size_mm + self.shaft_ei_um / 1000, 4),
                round(self.size_mm + self.shaft_es_um / 1000, 4))

    @property
    def clearance_um(self) -> tuple[float, float]:
        """(min, max) clearance. Negative values are interference."""
        return (self.hole_ei_um - self.shaft_es_um,
                self.hole_es_um - self.shaft_ei_um)


def fit(spec: str, size_mm: float | None = None) -> FitResult:
    """Compute a hole-basis fit, e.g. fit("25 H7/g6") or fit("H7/g6", 25).

    v0.1 scope: hole H with grades 5 to 11, shaft letters
    c d e f g h js k m n p s u with grades 5 to 11, sizes over 0 up to
    and including 500 mm. Anything else raises NotImplementedError.
    """
    m = _SPEC.match(spec)
    if not m:
        raise ValueError(
            f"could not parse fit spec '{spec}'; expected like '25 H7/g6' "
            "(hole-basis: hole letter H)")
    if m.group("size") is not None:
        if size_mm is not None:
            raise ValueError("size given both in the spec and as an argument")
        size_mm = float(m.group("size"))
    if size_mm is None:
        raise ValueError("no nominal size given")

    hole_grade = int(m.group("hole_grade"))
    shaft_letter = m.group("shaft")
    shaft_grade = int(m.group("shaft_grade"))
    if hole_grade not in GRADES or shaft_grade not in GRADES:
        raise NotImplementedError(
            f"grades outside IT5 to IT11 are not in the v0.1 scope")
    if shaft_letter != "js" and shaft_letter not in SHAFT_LETTERS:
        raise NotImplementedError(
            f"shaft letter '{shaft_letter}' is outside the v0.1 scope "
            f"(supported: {', '.join(SHAFT_LETTERS)})")

    hole_it = it_value(size_mm, hole_grade)
    shaft_it = it_value(size_mm, shaft_grade)

    hole_ei, hole_es = 0, hole_it  # H hole: EI = 0, ES = +IT

    if shaft_letter == "js":
        shaft_es: float = shaft_it / 2
        shaft_ei: float = -shaft_it / 2
    else:
        dev = shaft_deviation(size_mm, shaft_letter, shaft_grade)
        if dev <= 0 and shaft_letter in "cdefgh":
            shaft_es = dev
            shaft_ei = dev - shaft_it
        else:
            shaft_ei = dev
            shaft_es = dev + shaft_it

    c_min = hole_ei - shaft_es
    c_max = hole_es - shaft_ei
    if c_min >= 0:
        kind = "clearance"
    elif c_max <= 0:
        kind = "interference"
    else:
        kind = "transition"

    meaning = _MEANINGS.get((str(hole_grade), f"{shaft_letter}{shaft_grade}"),
                            f"{kind} fit")
    return FitResult(
        spec=f"{size_mm:g} H{hole_grade}/{shaft_letter}{shaft_grade}",
        size_mm=float(size_mm),
        hole_es_um=hole_es, hole_ei_um=hole_ei,
        shaft_es_um=shaft_es, shaft_ei_um=shaft_ei,
        kind=kind, meaning=meaning)
