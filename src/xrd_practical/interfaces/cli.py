"""`xrdp` command line."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from xrd_practical.adapters.pattern_io import TEXT_SUFFIXES
from xrd_practical.adapters.qualx import QualxSearch, find_qualx
from xrd_practical.adapters.rietveld import GsasUnavailable
from xrd_practical.adapters.synthetic import simulate_powder, simulate_scan, write_xy
from xrd_practical.application.run_all import run_all
from xrd_practical.domain.bragg import d_cubic, offset_angle, two_theta
from xrd_practical.interfaces.wiring import DEFAULT_REFS, build_toolkit


def _data_files(paths: Sequence[Path]) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        if p.is_dir():
            out += sorted(f for f in p.iterdir() if f.suffix.lower() in TEXT_SUFFIXES)
        elif p.exists():
            out.append(p)
        else:
            raise FileNotFoundError(f"no such file or folder: {p}")
    return out


def cmd_run(a: argparse.Namespace) -> int:
    kit = build_toolkit(a.refs, a.instprm, not a.no_rietveld)
    report = run_all(_data_files(a.inputs), a.out, kit)
    print(f"{len(report.scans)} peak scan(s), {len(report.powders)} powder pattern(s) -> {a.out}/summary.md")
    for p in report.problems:
        print(f"problem: {p}", file=sys.stderr)
    return 1 if report.problems else 0


def cmd_predict(a: argparse.Namespace) -> int:
    hkl = tuple(int(c) for c in a.hkl)
    print(f"d = {d_cubic(a.a, hkl):.4f} Å, 2θ = {two_theta(d_cubic(a.a, hkl)):.2f}°")  # type: ignore[arg-type]
    if a.surface:
        print(f"offset ({a.surface}):({a.hkl}) = {offset_angle(tuple(int(c) for c in a.surface), hkl):.2f}°")  # type: ignore[arg-type]
    return 0


def cmd_search(a: argparse.Namespace) -> int:
    for c in QualxSearch(find_qualx(a.qualx)).search(a.pattern, a.elements):
        print(f"{c.card_id}\t{c.formula}\t{c.space_group}\t{c.name}")
    return 0


def cmd_demo(a: argparse.Namespace) -> int:
    a.out.mkdir(parents=True, exist_ok=True)
    write_xy(
        simulate_powder({DEFAULT_REFS / "LiF.cif": 0.3, DEFAULT_REFS / "NaCl.cif": 0.7}), a.out / "mix_LiF30_NaCl70.xy"
    )
    write_xy(simulate_scan(44.95), a.out / "LiF_002.xy")
    print(f"wrote synthetic LiF/NaCl 30:70 powder and LiF 002 scan to {a.out}")
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="xrdp", description="One-command XRD practical analysis.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="analyse every .xy/.csv/.txt file: peak scans and powder patterns")
    r.add_argument("inputs", nargs="+", type=Path, help="data files or folders")
    r.add_argument("--out", type=Path, default=Path("out"))
    r.add_argument("--refs", type=Path, help="folder of reference CIFs (must include corundum.cif)")
    r.add_argument("--instprm", type=Path, help="GSAS-II instrument parameter file")
    r.add_argument("--no-rietveld", action="store_true", help="skip GSAS-II refinement")
    r.set_defaults(func=cmd_run)
    pr = sub.add_parser("predict", help="2θ of a cubic reflection, and its offset from a surface plane")
    pr.add_argument("a", type=float, help="lattice parameter (Å)")
    pr.add_argument("hkl", help="e.g. 204")
    pr.add_argument("--surface", help="surface plane, e.g. 001")
    pr.set_defaults(func=cmd_predict)
    s = sub.add_parser("search", help="QualX3 + COD candidate search restricted to elements")
    s.add_argument("pattern", type=Path)
    s.add_argument("elements", nargs="+", help="e.g. Li Na K Rb F Cl")
    s.add_argument("--qualx", help="path to the qualx executable")
    s.set_defaults(func=cmd_search)
    d = sub.add_parser("demo", help="write synthetic test data with known answers")
    d.add_argument("--out", type=Path, default=Path("demo-data"))
    d.set_defaults(func=cmd_demo)
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (GsasUnavailable, FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
