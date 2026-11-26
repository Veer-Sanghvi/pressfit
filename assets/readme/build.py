"""Regenerate every number the README and its banner show, from pressfit itself.

Run from the repo root:  python assets/readme/build.py

Writes
  assets/readme/scene/fit-data.json   the fit the 3D banner annotates (25 H7/g6)
  assets/readme/zones.svg             the ten preferred fits at 25 mm, animated
  README.md                           the CLI block and the fits table between
                                      the <!-- generated:... --> markers
Then `node assets/readme/scene/render.js` turns the scene into banner.png.
Nothing in these three outputs is typed by hand.
"""
from __future__ import annotations

import io
import json
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from pressfit import __version__, fit  # noqa: E402
from pressfit.cli import main as cli_main  # noqa: E402

HERE = Path(__file__).resolve().parent
SIZE = 25
BANNER_FIT = "H7/g6"
PREFERRED = ["H11/c11", "H9/d9", "H8/f7", "H7/g6", "H7/h6",
             "H7/k6", "H7/n6", "H7/p6", "H7/s6", "H7/u6"]


def cli_text(spec: str, size: float) -> str:
    buf = io.StringIO()
    with redirect_stdout(buf):
        cli_main([spec, str(size)])
    return buf.getvalue().rstrip()


def num(v: float) -> str:
    return f"{v:g}"


def result_text(f) -> str:
    c_min, c_max = f.clearance_um
    if c_min >= 0:
        return f"clearance {num(c_min)} to {num(c_max)}"
    if c_max <= 0:
        return f"interference {num(-c_max)} to {num(-c_min)}"
    return f"{num(-c_min)} interference to {num(c_max)} clearance"


# ---- scene data ----------------------------------------------------------
f = fit(BANNER_FIT, SIZE)
scene = {
    "generated_by": f"pressfit {__version__}, assets/readme/build.py",
    "spec": f.spec, "size_mm": f.size_mm, "kind": f.kind, "meaning": f.meaning,
    "hole": {"es_um": f.hole_es_um, "ei_um": f.hole_ei_um, "limits_mm": f.hole_limits_mm},
    "shaft": {"es_um": f.shaft_es_um, "ei_um": f.shaft_ei_um, "limits_mm": f.shaft_limits_mm},
    "clearance_um": f.clearance_um,
    "result": result_text(f) + " um",
    "version": __version__,
}
(HERE / "scene" / "fit-data.json").write_text(json.dumps(scene, indent=2) + "\n")

# ---- README blocks -------------------------------------------------------
rows = []
for spec in PREFERRED:
    r = fit(spec, SIZE)
    rows.append(
        f"| `{spec}` | {r.hole_es_um:+g} / {r.hole_ei_um:+g} | {r.shaft_es_um:+g} / {r.shaft_ei_um:+g} "
        f"| {r.kind} | {result_text(r)} | {r.meaning.split(':')[0]} |")
table = "\n".join([
    f"All ten ISO/ANSI preferred hole-basis fits at {SIZE} mm, deviations in um "
    f"(upper / lower), as `pressfit {__version__}` prints them:",
    "",
    "| Fit | Hole | Shaft | Kind | Result (um) | Feels like |",
    "|---|---|---|---|---|---|",
    *rows,
])
cli_block = "```\n$ pressfit H7/g6 25\n" + cli_text("H7/g6", SIZE) + "\n```"


def splice(text: str, name: str, body: str) -> str:
    pat = re.compile(rf"(<!-- generated:{name} -->\n).*?(<!-- /generated:{name} -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"README is missing the generated:{name} markers")
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)


readme = ROOT / "README.md"
text = readme.read_text()
text = splice(text, "cli", cli_block)
text = splice(text, "fits", table)
readme.write_text(text)

# ---- animated tolerance-zone chart ---------------------------------------
# Classic ISO chart: zero line = nominal, hole H zone above it, each shaft zone
# where the standard puts it. Vertical axis in um, to scale. CSS only, so it
# animates inside GitHub's <img>.
LIME, INK, MUTED, BORDER, BG = "#C6F432", "#FFFFFF", "#A3A3A6", "#2A2A2D", "#0B0B0C"
W, H = 960, 350
left, right, top, bottom = 72, 24, 40, 76
fits = [(spec, fit(spec, SIZE)) for spec in PREFERRED]
lo = min(r.shaft_ei_um for _, r in fits)
hi = max(max(r.hole_es_um, r.shaft_es_um) for _, r in fits)
span = hi - lo
scale = (H - top - bottom) / span
y_of = lambda um: top + (hi - um) * scale  # noqa: E731
zero = y_of(0)
col = (W - left - right) / len(fits)
period = 2.2 * len(fits)
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'role="img" aria-label="Tolerance zones of the ten preferred hole-basis fits at {SIZE} mm, from pressfit">',
    "<style>",
    f"text{{font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace;fill:{MUTED};font-size:11px}}",
    ".zone{opacity:.55}.sz{fill:#E6E6E8}.hz{fill:" + LIME + "}",
    ".lbl{fill:" + INK + ";font-size:12px;font-weight:600}",
    ".res{font-size:10.5px}",
    "@media (prefers-reduced-motion:no-preference){",
    f".g{{animation:lit {period:.1f}s linear infinite}}",
    "@keyframes lit{0%,5%{opacity:1}10%,100%{opacity:.42}}",
    "}",
    "</style>",
    f'<rect width="{W}" height="{H}" fill="{BG}"/>',
]
# um gridlines every 50 um
step = 50
g = (lo // step) * step
while g <= hi:
    y = y_of(g)
    parts.append(f'<line x1="{left}" x2="{W - right}" y1="{y:.1f}" y2="{y:.1f}" stroke="{BORDER}" stroke-width="1"/>')
    parts.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{g:+d}</text>')
    g += step
parts.append(f'<line x1="{left}" x2="{W - right}" y1="{zero:.1f}" y2="{zero:.1f}" stroke="{INK}" stroke-width="1.2"/>')
parts.append(f'<text x="{left}" y="{top - 16}" class="lbl">{SIZE} mm nominal, hole basis. Zero line = nominal size; vertical axis in um, to scale.</text>')
for i, (spec, r) in enumerate(fits):
    x0 = left + i * col + 10
    w = col - 20
    hole_h = max(1.5, (r.hole_es_um - r.hole_ei_um) * scale)
    shaft_h = max(1.5, (r.shaft_es_um - r.shaft_ei_um) * scale)
    delay = i * (period / len(fits))
    parts.append(f'<g class="g" style="animation-delay:{delay:.1f}s">')
    parts.append(f'<rect class="zone hz" x="{x0:.1f}" y="{y_of(r.hole_es_um):.1f}" width="{w * 0.42:.1f}" height="{hole_h:.1f}"/>')
    parts.append(f'<rect class="zone sz" x="{x0 + w * 0.5:.1f}" y="{y_of(r.shaft_es_um):.1f}" width="{w * 0.5:.1f}" height="{shaft_h:.1f}"/>')
    parts.append(f'<rect x="{x0 + w * 0.5:.1f}" y="{y_of(r.shaft_es_um):.1f}" width="{w * 0.5:.1f}" height="{shaft_h:.1f}" fill="none" stroke="#E6E6E8" stroke-width="1"/>')
    parts.append(f'<rect x="{x0:.1f}" y="{y_of(r.hole_es_um):.1f}" width="{w * 0.42:.1f}" height="{hole_h:.1f}" fill="none" stroke="{LIME}" stroke-width="1"/>')
    parts.append(f'<text x="{x0 + w / 2:.1f}" y="{H - bottom + 20}" text-anchor="middle" class="lbl">{spec}</text>')
    c_min, c_max = r.clearance_um
    parts.append(f'<text x="{x0 + w / 2:.1f}" y="{H - bottom + 36}" text-anchor="middle" class="res">{r.kind}</text>')
    parts.append(f'<text x="{x0 + w / 2:.1f}" y="{H - bottom + 50}" text-anchor="middle" class="res">{c_min:+g} to {c_max:+g}</text>')
    parts.append("</g>")
parts.append(f'<rect x="{left}" y="{H - 14}" width="10" height="10" fill="{LIME}" opacity=".6"/><text x="{left + 16}" y="{H - 5}">hole H zone</text>')
parts.append(f'<rect x="{left + 120}" y="{H - 14}" width="10" height="10" fill="#E6E6E8" opacity=".6"/><text x="{left + 136}" y="{H - 5}">shaft zone</text>')
parts.append(f'<text x="{left + 230}" y="{H - 5}">range = clearance in um, negative is interference</text>')
parts.append(f'<text x="{W - right}" y="{H - 5}" text-anchor="end">generated by assets/readme/build.py from pressfit {__version__}</text>')
parts.append("</svg>")
(HERE / "zones.svg").write_text("\n".join(parts) + "\n")

print(f"wrote scene/fit-data.json, zones.svg and README blocks from pressfit {__version__}")
