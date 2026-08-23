"""ISO 286-1 data tables for the v0.1 scope.

All values in micrometers (um), sizes in millimeters. Values are the
published standard-table numbers, entered by hand and cross-checked two
ways: against a second published source and against the ISO derivation
formulas where those round cleanly (see tests). The tables, not the
formulas, are the source of truth here, because ISO's own rounding of
the formula results is not reproducible by naive rounding.

Band convention: "over a, up to and including b". A nominal size sits in
the band (a, b].
"""

# Main size bands for standard tolerances (IT grades), mm.
IT_BANDS = [3, 6, 10, 18, 30, 50, 80, 120, 180, 250, 315, 400, 500]

# Standard tolerance values IT5..IT11 per band, um. Row order matches IT_BANDS.
IT = {
    5:  [4, 5, 6, 8, 9, 11, 13, 15, 18, 20, 23, 25, 27],
    6:  [6, 8, 9, 11, 13, 16, 19, 22, 25, 29, 32, 36, 40],
    7:  [10, 12, 15, 18, 21, 25, 30, 35, 40, 46, 52, 57, 63],
    8:  [14, 18, 22, 27, 33, 39, 46, 54, 63, 72, 81, 89, 97],
    9:  [25, 30, 36, 43, 52, 62, 74, 87, 100, 115, 130, 140, 155],
    10: [40, 48, 58, 70, 84, 100, 120, 140, 160, 185, 210, 230, 250],
    11: [60, 75, 90, 110, 130, 160, 190, 220, 250, 290, 320, 360, 400],
}

# Fundamental deviations for shafts, um.
# For letters a..h the value is es (upper deviation, negative or zero).
# For letters k..u the value is ei (lower deviation, positive).
# Letters on the main IT bands use a simple 13-value list; letters that the
# standard defines on intermediate bands use a list of (upper_size, value).

DEV_MAIN = {
    # es values (negative)
    "d": [-20, -30, -40, -50, -65, -80, -100, -120, -145, -170, -190, -210, -230],
    "e": [-14, -20, -25, -32, -40, -50, -60, -72, -85, -100, -110, -125, -135],
    "f": [-6, -10, -13, -16, -20, -25, -30, -36, -43, -50, -56, -62, -68],
    "g": [-2, -4, -5, -6, -7, -9, -10, -12, -14, -15, -17, -18, -20],
    "h": [0] * 13,
    # ei values (positive). k applies to grades 4..7 only; other grades get 0.
    "k": [0, 1, 1, 1, 2, 2, 2, 3, 3, 4, 4, 4, 5],
    "m": [2, 4, 6, 7, 8, 9, 11, 13, 15, 17, 20, 21, 23],
    "n": [4, 8, 10, 12, 15, 17, 20, 23, 27, 31, 34, 37, 40],
    "p": [6, 12, 15, 18, 22, 26, 32, 37, 43, 50, 56, 62, 68],
}

DEV_SUBBAND = {
    # es values (negative), intermediate bands
    "c": [(3, -60), (6, -70), (10, -80), (18, -95), (30, -110), (40, -120),
          (50, -130), (65, -140), (80, -150), (100, -170), (120, -180),
          (140, -200), (160, -210), (180, -230), (200, -240), (225, -260),
          (250, -280), (280, -300), (315, -330), (355, -360), (400, -400),
          (450, -440), (500, -480)],
    # ei values (positive), intermediate bands
    "s": [(3, 14), (6, 19), (10, 23), (18, 28), (30, 35), (50, 43), (65, 53),
          (80, 59), (100, 71), (120, 79), (140, 92), (160, 100), (180, 108),
          (200, 122), (225, 130), (250, 140), (280, 158), (315, 170),
          (355, 190), (400, 208), (450, 232), (500, 252)],
    "u": [(3, 18), (6, 23), (10, 28), (18, 33), (24, 41), (30, 48), (40, 60),
          (50, 70), (65, 87), (80, 102), (100, 124), (120, 144), (140, 170),
          (160, 190), (180, 210), (200, 236), (225, 258), (250, 284),
          (280, 315), (315, 350), (355, 390), (400, 435), (450, 490),
          (500, 540)],
}

SHAFT_LETTERS = sorted(list(DEV_MAIN) + list(DEV_SUBBAND) + ["js"])
GRADES = sorted(IT)
MAX_SIZE = 500.0


def band_index(size_mm: float) -> int:
    """Index into the main IT bands for a nominal size. Bands are (a, b]."""
    if not 0 < size_mm <= MAX_SIZE:
        raise ValueError(f"size must be in (0, {MAX_SIZE:g}] mm, got {size_mm}")
    for i, upper in enumerate(IT_BANDS):
        if size_mm <= upper:
            return i
    raise AssertionError("unreachable")


def it_value(size_mm: float, grade: int) -> int:
    """Standard tolerance IT for a size and grade, um."""
    if grade not in IT:
        raise NotImplementedError(
            f"IT{grade} is outside the v0.1 scope (IT5 to IT11)")
    return IT[grade][band_index(size_mm)]


def shaft_deviation(size_mm: float, letter: str, grade: int) -> int:
    """Fundamental deviation for a shaft letter, um.

    Returns es for letters a..h (negative or zero) and ei for k..u
    (positive). js has no fundamental deviation and is handled by the
    caller as a symmetric +/- IT/2 zone.
    """
    if letter == "js":
        raise ValueError("js is symmetric; it has no fundamental deviation")
    if letter in DEV_MAIN:
        value = DEV_MAIN[letter][band_index(size_mm)]
        if letter == "k" and not 4 <= grade <= 7:
            return 0  # ISO rule: k reverts to 0 outside grades 4..7
        return value
    if letter in DEV_SUBBAND:
        band_index(size_mm)  # range check
        for upper, value in DEV_SUBBAND[letter]:
            if size_mm <= upper:
                return value
    raise NotImplementedError(
        f"shaft letter '{letter}' is outside the v0.1 scope "
        f"(supported: {', '.join(SHAFT_LETTERS)})")
