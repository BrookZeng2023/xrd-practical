"""`xrdp` command line."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from xrd_practical.adapters.gsas_env import GsasUnavailable
from xrd_practical.interfaces import commands as c


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="xrdp", description="One-command XRD practical analysis.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="analyse data files or folders (no argument: choose a folder)")
    r.add_argument("inputs", nargs="*", type=Path, help="data files or folders")
    r.add_argument("--out", type=Path, help=f"output folder (default: <data folder>/{c.RESULTS})")
    r.add_argument("--refs", type=Path, help="folder of reference CIFs (must include corundum.cif)")
    r.add_argument("--instprm", type=Path, help="GSAS-II instrument parameter file")
    r.add_argument("--no-rietveld", action="store_true", help="skip GSAS-II refinement")
    r.add_argument("--open", action="store_true", help="open the output folder when done")
    r.set_defaults(func=c.cmd_run)
    s = sub.add_parser("setup", help="download GSAS-II, QualX3 and the COD database (once)")
    s.add_argument("--no-qualx", action="store_true", help="only GSAS-II")
    s.add_argument("--no-shortcut", action="store_true", help="do not put an icon on the desktop")
    s.add_argument("--force", action="store_true", help="reinstall")
    s.set_defaults(func=c.cmd_setup)
    pr = sub.add_parser("predict", help="2θ of a cubic reflection, and its offset from a surface plane")
    pr.add_argument("a", type=float, help="lattice parameter (Å)")
    pr.add_argument("hkl", help="e.g. 204")
    pr.add_argument("--surface", help="surface plane, e.g. 001")
    pr.set_defaults(func=c.cmd_predict)
    q = sub.add_parser("search", help="QualX3 + COD candidate search restricted to elements")
    q.add_argument("pattern", type=Path)
    q.add_argument("elements", nargs="+", help="e.g. Li Na K Rb F Cl")
    q.add_argument("--qualx", help="path to the qualx executable")
    q.set_defaults(func=c.cmd_search)
    d = sub.add_parser("demo", help="write synthetic test data with known answers")
    d.add_argument("--out", type=Path, default=Path("demo-data"))
    d.add_argument("--xrdml", action="store_true", help="write the powder pattern as .xrdml instead of .xy")
    d.set_defaults(func=c.cmd_demo)
    return p


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # 2θ, Å on a Windows console must not crash the run
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(errors="replace")
    args = parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (GsasUnavailable, FileNotFoundError, ValueError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
