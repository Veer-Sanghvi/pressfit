<p align="center">
  <img src="assets/readme/banner.png" alt="Section view of a steel shaft in a bearing housing with its ISO 286 tolerance zones drawn exaggerated and labelled: hole 25.0210 / 25.0000 mm, shaft 24.9930 / 24.9800 mm, clearance 7 to 41 micrometres" width="100%">
</p>

<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/wordmark-dark.png"><img src="assets/readme/wordmark-light.png" alt="pressfit" height="56"></picture></h1>

ISO 286 limits and fits without the ad-covered web calculator. One command, the numbers a machinist actually needs, zero dependencies.

<p>
  <a href="https://pypi.org/project/pressfit/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/pressfit?style=flat-square&color=C6F432&labelColor=141415"></a>
  <a href="https://pypi.org/project/pressfit/"><img alt="Python versions" src="https://img.shields.io/pypi/pyversions/pressfit?style=flat-square&labelColor=141415"></a>
  <a href="https://github.com/Veer-Sanghvi/pressfit/actions/workflows/ci.yml"><img alt="CI status" src="https://img.shields.io/github/actions/workflow/status/Veer-Sanghvi/pressfit/ci.yml?branch=main&style=flat-square&labelColor=141415"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/github/license/Veer-Sanghvi/pressfit?style=flat-square&labelColor=141415"></a>
  <img alt="zero dependencies" src="https://img.shields.io/badge/dependencies-zero-C6F432?style=flat-square&labelColor=141415">
</p>

## Quick start

```
pip install pressfit
```

Python 3.9+, standard library only. Nothing to break, nothing to pin.

<!-- generated:cli -->
```
$ pressfit H7/g6 25
25 H7/g6   [clearance]
  hole       +21 /    +0 um   ->  25.0210 / 25.0000 mm
  shaft       -7 /   -20 um   ->  24.9930 / 24.9800 mm
  clearance  7 to 41 um
  sliding fit: moves freely by hand, locates closely
```
<!-- /generated:cli -->

```python
from pressfit import fit

f = fit("25 H7/p6")
f.kind             # 'interference'
f.clearance_um     # (-35, -1): negative means interference
f.shaft_limits_mm  # (25.022, 25.035)
```

## What it does

- Hole-basis fits (hole H), sizes over 0 up to and including 500 mm, IT grades 5 to 11, shaft letters c, d, e, f, g, h, js, k, m, n, p, s, u. That is the whole ISO and ANSI B4.2 preferred-fit set (H11/c11 loose running through H7/u6 force fit) plus their neighbors.
- Limits in mm for the drawing, deviations in um exactly as the standard prints them.
- Fit kind (clearance, transition, interference) with the min and max value, and a plain-language note on what each preferred fit feels like at assembly.
- Loud errors outside scope. `H7/z6` tells you it is not implemented; it never invents a number. A tolerance tool that guesses is worse than no tool.
- One source file of tables, one of logic, one CLI. No runtime dependencies.

## The preferred fits, from pressfit

<!-- generated:fits -->
All ten ISO/ANSI preferred hole-basis fits at 25 mm, deviations in um (upper / lower), as `pressfit 0.1.0` prints them:

| Fit | Hole | Shaft | Kind | Result (um) | Feels like |
|---|---|---|---|---|---|
| `H11/c11` | +130 / +0 | -110 / -240 | clearance | clearance 110 to 370 | loose running fit |
| `H9/d9` | +52 / +0 | -65 / -117 | clearance | clearance 65 to 169 | free running fit |
| `H8/f7` | +33 / +0 | -20 / -41 | clearance | clearance 20 to 74 | close running fit |
| `H7/g6` | +21 / +0 | -7 / -20 | clearance | clearance 7 to 41 | sliding fit |
| `H7/h6` | +21 / +0 | +0 / -13 | clearance | clearance 0 to 34 | locational clearance fit |
| `H7/k6` | +21 / +0 | +15 / +2 | transition | 15 interference to 19 clearance | locational transition fit |
| `H7/n6` | +21 / +0 | +28 / +15 | transition | 28 interference to 6 clearance | locational transition fit |
| `H7/p6` | +21 / +0 | +35 / +22 | interference | interference 1 to 35 | locational interference fit |
| `H7/s6` | +21 / +0 | +48 / +35 | interference | interference 14 to 48 | medium drive fit |
| `H7/u6` | +21 / +0 | +61 / +48 | interference | interference 27 to 61 | force fit |
<!-- /generated:fits -->

<p align="center">
  <img src="assets/readme/zones.svg" alt="Tolerance-zone chart of the ten preferred hole-basis fits at 25 mm: the hole H zone above the zero line and each shaft zone where ISO 286 places it, vertical axis in micrometres" width="100%">
</p>

The table and the chart are written by [`assets/readme/build.py`](assets/readme/build.py), which imports the package and runs it; nothing in them is typed by hand.

## Why trust it

- The published standard tables are the source of truth, not the derivation formulas. ISO's own rounding of the formula results cannot be reproduced by naive rounding, so the tables are entered as data and the formulas serve as a cross-check in the test suite.
- Every supported preferred fit is tested against published table rows across the size range: [tests/test_known_fits.py](tests/test_known_fits.py) is the acceptance spec, and it reads like a fit table because it is one.
- The ISO rule quirks are implemented, not skipped: js is a symmetric zone, k reverts to zero deviation outside grades 4 to 7, and c, s, u use the standard's finer size sub-bands.
- Community verification is the roadmap: [VERIFICATIONS.md](VERIFICATIONS.md) collects rows checked by other engineers against their own handbook or shop table, and every row makes the package more trustworthy. Checking one is a five-minute contribution.

## Decisions, and why

- **Table-driven, formula-checked.** Hand-entered standard values with a formula cross-check catches typos in both directions.
- **Loud errors outside scope.** `H7/z6` tells you it is not implemented; it never invents a number.
- **Micrometers inside, millimeters out.** Deviations are integers in um exactly as the standard prints them; absolute limits come out in mm for the drawing.
- **Plain-language fit meanings.** Each preferred fit says what it feels like at assembly (slip by hand, light tap, arbor press), because that is how a fit is actually chosen.
- **Zero dependencies.** A lookup this fundamental should not drag in anything.
- **Prior art, named.** `isofits` on PyPI computes ISO tolerances too. pressfit differs on the things this README is about: the acceptance table shipped as tests, a CLI with plain-language fit meanings, loud errors outside scope, and a community verification model.

## Verification ledger

[VERIFICATIONS.md](VERIFICATIONS.md) is the ledger. Every row is a fit someone other than the maintainer computed with pressfit and checked against an independent source: a Machinery's Handbook edition, a standards excerpt, a vendor fit table, or a shop chart on the wall. Rows of agreement build trust; a row of disagreement is a bug report and gets fixed with credit.

## Contributing

The five-minute contribution: run one fit, check it against a source you have, and add a row to [VERIFICATIONS.md](VERIFICATIONS.md). Disagreements are the most valuable rows; [open an issue](https://github.com/Veer-Sanghvi/pressfit/issues) with your source and the numbers.

Bigger items, in rough priority, from [CONTRIBUTING.md](CONTRIBUTING.md):

- ANSI B4.1 inch fits (RC, LC, LT, LN, FN classes) as a parallel module.
- Shaft-basis fits (hole letters, h shafts).
- More shaft letters toward full ISO 286 coverage, added with published rows in the tests.
- A tolerance-zone diagram for the CLI.

Ground rules: every new value arrives with a published reference and a matching row in the tests, no formula-only values, zero runtime dependencies stays true. Run the checks with `python -m pytest`.

## Standards note

This package implements the ISO 286 fit system from its published derivation formulas and verifies against published values that appear across standard engineering references. It reproduces no part of any standard document. For contract work, verify against the current official standard; see stated limits.

## Stated limits

- v0.1 is hole-basis only; shaft-basis (h-shaft) fits and hole letters other than H are not implemented yet.
- Values are checked against published references, not against a purchased copy of the current standard revision.
- Temperature, surface finish, form error, and material behavior all move real fits; this tool gives the geometric limits, and engineering judgment does the rest.

## Related research

Each line says what the paper covers and where it touches pressfit. None of them claims pressfit extends it.

1. [Truman and Booker (2007). Analysis of a shrink-fit failure on a gear hub/shaft assembly. Engineering Failure Analysis.](https://doi.org/10.1016/j.engfailanal.2006.03.008) A real failure case driven by interference-fit stresses, the downstream consequence of the fit class pressfit reports.
2. [Strozzi et al. (2011). Normalization of the stress concentrations at the rounded edges of a shaft-hub interference fit. The Journal of Strain Analysis for Engineering Design.](https://doi.org/10.1177/0309324711403845) Turns interference-fit edge stresses into design charts, the next calculation after pressfit gives the interference range.
3. [Croccolo et al. (2012). Normalization of the stress concentrations at the rounded edges of a shaft-hub interference fit: extension to the case of a hollow shaft. The Journal of Strain Analysis for Engineering Design.](https://doi.org/10.1177/0309324712439982) Extends the same charts to hollow shafts, a common case for press-fit parts.
4. [Saeed et al. (2023). Artificial Intelligence Techniques for Improving Cylindrical Shrink-Fit Shaft-Hub Couplings. Proceedings of the Design Society.](https://doi.org/10.1017/pds.2023.65) Recent work on automating shaft-hub fit design, the same task pressfit speeds up for standard ISO fits.

## Cite

GitHub reads [`CITATION.cff`](CITATION.cff); the "Cite this repository" button in the sidebar gives APA and BibTeX.

```
Sanghvi, V. pressfit: ISO 286 limits and fits from the terminal (Version 0.1.0) [Computer software]. https://github.com/Veer-Sanghvi/pressfit
```

## Banner

[`assets/readme/banner.png`](assets/readme/banner.png) is a headless render of a three.js scene, [`assets/readme/scene/scene.html`](assets/readme/scene/scene.html), that reads its numbers from `scene/fit-data.json`. Regenerate with `python assets/readme/build.py`, then `cd assets/readme/scene && npm install && node render.js`.

---

Veer Sanghvi · Mechanical Engineering, Wentworth Institute of Technology · [portfolio](https://veer-sanghvi.github.io/)
