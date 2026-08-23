"""Acceptance tests: every row here is a published preferred-fit table value.

Each case is (spec, size, hole_es, hole_ei, shaft_es, shaft_ei) in um,
taken from the ISO 286 / ANSI B4.2 preferred hole-basis fit tables as
printed in standard engineering references. The table is the spec; if
these fail, the package is wrong, not the table.
"""
import pytest

from pressfit import fit

PUBLISHED = [
    # the classic 25 mm column
    ("H11/c11", 25, +130, 0, -110, -240),
    ("H9/d9",   25, +52,  0, -65,  -117),
    ("H8/f7",   25, +33,  0, -20,  -41),
    ("H7/g6",   25, +21,  0, -7,   -20),
    ("H7/h6",   25, +21,  0, 0,    -13),
    ("H7/k6",   25, +21,  0, +15,  +2),
    ("H7/n6",   25, +21,  0, +28,  +15),
    ("H7/p6",   25, +21,  0, +35,  +22),
    ("H7/s6",   25, +21,  0, +48,  +35),
    ("H7/u6",   25, +21,  0, +61,  +48),
    # spread across the size range
    ("H7/g6",   10, +15,  0, -5,   -14),
    ("H7/g6",   50, +25,  0, -9,   -25),
    ("H7/h6",  100, +35,  0, 0,    -22),
    ("H7/k6",    6, +12,  0, +9,   +1),
    ("H8/f7",   40, +39,  0, -25,  -50),
    ("H9/d9",    3, +25,  0, -20,  -45),
    ("H7/p6",  120, +35,  0, +59,  +37),
    ("H7/s6",  160, +40,  0, +125, +100),
    ("H7/u6",   80, +30,  0, +121, +102),
    ("H11/c11", 450, +400, 0, -440, -840),
    ("H7/n6",  300, +52,  0, +66,  +34),
    ("H7/e7",   30, +21,  0, -40,  -61),
    ("H8/m7",   18, +27,  0, +25,  +7),
]


@pytest.mark.parametrize("spec,size,h_es,h_ei,s_es,s_ei", PUBLISHED)
def test_published_row(spec, size, h_es, h_ei, s_es, s_ei):
    r = fit(spec, size)
    assert r.hole_es_um == h_es, f"{spec}@{size}: hole ES {r.hole_es_um} != {h_es}"
    assert r.hole_ei_um == h_ei
    assert r.shaft_es_um == s_es, f"{spec}@{size}: shaft es {r.shaft_es_um} != {s_es}"
    assert r.shaft_ei_um == s_ei, f"{spec}@{size}: shaft ei {r.shaft_ei_um} != {s_ei}"


def test_classifications():
    assert fit("25 H7/g6").kind == "clearance"
    assert fit("25 H7/h6").kind == "clearance"   # zero-line contact still assembles
    assert fit("25 H7/k6").kind == "transition"
    assert fit("25 H7/n6").kind == "transition"
    assert fit("25 H7/p6").kind == "interference"
    assert fit("25 H7/u6").kind == "interference"


def test_clearance_numbers():
    assert fit("25 H7/g6").clearance_um == (7, 41)
    assert fit("25 H7/p6").clearance_um == (-35, -1)


def test_js_symmetric():
    r = fit("25 H7/js6")
    assert r.shaft_es_um == 6.5 and r.shaft_ei_um == -6.5
    assert r.kind == "transition"


def test_k_reverts_outside_grades_4_to_7():
    r = fit("25 H8/k8")
    assert r.shaft_ei_um == 0  # ISO rule: k has zero deviation outside IT4..IT7
