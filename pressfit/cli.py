"""Command line front end: `pressfit H7/g6 25` or `pressfit "25 H7/g6"`."""
from __future__ import annotations

import sys

from . import __version__, fit


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args or args[0] in ("-h", "--help"):
        print("usage: pressfit FIT SIZE_MM      e.g. pressfit H7/g6 25\n"
              "       pressfit 'SIZE FIT'       e.g. pressfit '25 H7/g6'\n"
              f"pressfit {__version__}: ISO 286 hole-basis limits and fits")
        return 0
    if args[0] in ("-V", "--version"):
        print(__version__)
        return 0
    try:
        if len(args) == 2:
            result = fit(args[0], float(args[1]))
        else:
            result = fit(" ".join(args))
    except (ValueError, NotImplementedError) as exc:
        print(f"pressfit: {exc}", file=sys.stderr)
        return 2

    r = result
    lo_h, hi_h = r.hole_limits_mm
    lo_s, hi_s = r.shaft_limits_mm
    c_min, c_max = r.clearance_um

    def dev(v: float) -> str:
        return f"{v:+g}"

    print(f"{r.spec}   [{r.kind}]")
    print(f"  hole   {dev(r.hole_es_um):>7} / {dev(r.hole_ei_um):>5} um"
          f"   ->  {hi_h:.4f} / {lo_h:.4f} mm")
    print(f"  shaft  {dev(r.shaft_es_um):>7} / {dev(r.shaft_ei_um):>5} um"
          f"   ->  {hi_s:.4f} / {lo_s:.4f} mm")
    if c_min >= 0:
        print(f"  clearance  {c_min:g} to {c_max:g} um")
    elif c_max <= 0:
        print(f"  interference  {-c_max:g} to {-c_min:g} um")
    else:
        print(f"  transition  {-c_min:g} um interference to {c_max:g} um clearance")
    print(f"  {r.meaning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
