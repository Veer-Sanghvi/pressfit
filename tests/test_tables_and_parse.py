"""Structural checks: table shapes, band edges, formula cross-check, parsing,
and loud failures outside the v0.1 scope."""
import math

import pytest

from pressfit import fit
from pressfit.tables import DEV_MAIN, IT, IT_BANDS, band_index, it_value


def test_table_shapes():
    assert len(IT_BANDS) == 13
    for grade, row in IT.items():
        assert len(row) == 13, f"IT{grade} row length"
    for letter, row in DEV_MAIN.items():
        assert len(row) == 13, f"deviation row for {letter}"


def test_it_monotonic_in_grade_and_size():
    for i in range(13):
        col = [IT[g][i] for g in sorted(IT)]
        assert col == sorted(col), f"IT not monotonic in grade at band {i}"
    for g, row in IT.items():
        assert row == sorted(row), f"IT{g} not monotonic in size"


def test_band_edges_are_upper_inclusive():
    assert band_index(3) == 0 and band_index(3.001) == 1
    assert band_index(30) == 4 and band_index(30.5) == 5
    assert band_index(500) == 12


def test_formula_cross_check():
    """ISO derives IT from i = 0.45*D^(1/3) + 0.001*D with grade multipliers.
    Above 6 mm the published values sit within rounding of the formula;
    this guards against typos in the hand-entered table."""
    multipliers = {5: 7, 6: 10, 7: 16, 8: 25, 9: 40, 10: 64, 11: 100}
    lowers = [6] + IT_BANDS[2:-1]  # bands from (6,10] up
    for bi, (lo, hi) in enumerate(zip(lowers, IT_BANDS[2:]), start=2):
        d = math.sqrt(lo * hi)
        i_um = 0.45 * d ** (1 / 3) + 0.001 * d
        for grade, mult in multipliers.items():
            computed = mult * i_um
            table = IT[grade][bi]
            assert abs(computed - table) / table < 0.06, (
                f"IT{grade} band {lo}-{hi}: table {table} vs formula {computed:.1f}")


def test_parse_forms():
    assert fit("25 H7/g6").spec == fit("H7/g6", 25).spec
    with pytest.raises(ValueError):
        fit("H7/g6")            # no size anywhere
    with pytest.raises(ValueError):
        fit("25 H7/g6", 30)     # size given twice
    with pytest.raises(ValueError):
        fit("25 G7/h6")         # not hole-basis H


def test_out_of_scope_is_loud():
    with pytest.raises(NotImplementedError):
        fit("25 H7/z6")         # letter not in v0.1
    with pytest.raises(NotImplementedError):
        fit("25 H14/h14")       # grade outside 5..11
    with pytest.raises(ValueError):
        fit("600 H7/g6")        # beyond 500 mm
    with pytest.raises(ValueError):
        fit("0 H7/g6")


def test_limits_in_mm():
    r = fit("25 H7/g6")
    assert r.hole_limits_mm == (25.0, 25.021)
    assert r.shaft_limits_mm == (24.98, 24.993)
