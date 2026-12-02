"""Implementations of the `xrdp` subcommands."""

import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from xrd_practical.adapters.pattern_io import DATA_SUFFIXES
from xrd_practical.adapters.qualx import QualxSearch, find_qualx
from xrd_practical.adapters.setup import gsas, qualx
from xrd_practical.adapters.synthetic import simulate_powder, simulate_scan, write_xrdml, write_xy
from xrd_practical.application.run_all import run_all
from xrd_practical.domain.bragg import d_cubic, offset_angle, two_theta
from xrd_practical.interfaces.desktop import make_launcher, open_path, pick_folder
from xrd_practical.interfaces.wiring import DEFAULT_REFS, build_toolkit, gsas_ready

RESULTS = "xrdp-results"


def data_files(paths: Sequence[Path]) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        if p.is_dir():
            out += sorted(f for f in p.iterdir() if f.suffix.lower() in DATA_SUFFIXES)
        elif p.exists():
            out.append(p)
        else:
            raise FileNotFoundError(f"no such file or folder: {p}")
    if not out:
        raise FileNotFoundError(f"no data files ({', '.join(sorted(DATA_SUFFIXES))}) in {', '.join(map(str, paths))}")
    return out


def cmd_run(a: argparse.Namespace) -> int:
    inputs = a.inputs
    if not inputs:
        folder = pick_folder()
        if folder is None:
            print("no folder chosen", file=sys.stderr)
            return 2
        inputs = [folder]
    out = a.out or (inputs[0] if inputs[0].is_dir() else inputs[0].parent) / RESULTS
    rietveld = not a.no_rietveld and gsas_ready()
    if not a.no_rietveld and not rietveld:
        print("GSAS-II missing: Rietveld skipped. Run `xrdp setup` to add it.", file=sys.stderr)
    report = run_all(data_files(inputs), out, build_toolkit(a.refs, a.instprm, rietveld))
    print(f"{len(report.scans)} peak scan(s), {len(report.powders)} powder pattern(s) -> {out / 'summary.md'}")
    for p in report.problems:
        print(f"problem: {p}", file=sys.stderr)
    if a.open:
        open_path(out)
    return 1 if report.problems else 0


def cmd_setup(a: argparse.Namespace) -> int:
    steps: list[tuple[str, Callable[[], object]]] = [
        ("GSAS-II (Rietveld refinement, instrument file formats)", lambda: gsas.install(force=a.force))
    ]
    if not a.no_qualx:
        steps.append(("QualX3 (database search)", lambda: qualx.install(force=a.force)))
        steps.append(("COD database for QualX3 (~320 MB download)", lambda: qualx.install_database(force=a.force)))
    if not a.no_shortcut:
        steps.append(("Desktop icon", _launcher))
    for i, (label, step) in enumerate(steps, 1):
        print(f"[{i}/{len(steps)}] {label}")
        step()
    print("Setup complete.")
    return 0


def _launcher() -> None:
    path = make_launcher()
    print(f"double-click to analyse: {path}" if path else "no desktop folder found; use `xrdp run --open`")


def cmd_predict(a: argparse.Namespace) -> int:
    hkl = _hkl(a.hkl)
    print(f"d = {d_cubic(a.a, hkl):.4f} Å, 2θ = {two_theta(d_cubic(a.a, hkl)):.2f}°")
    if a.surface:
        print(f"offset ({a.surface}):({a.hkl}) = {offset_angle(_hkl(a.surface), hkl):.2f}°")
    return 0


def _hkl(text: str) -> tuple[int, int, int]:
    if len(text) != 3 or not text.isdigit():
        raise ValueError(f"hkl must be three digits, e.g. 204 (got {text!r})")
    return int(text[0]), int(text[1]), int(text[2])


def cmd_search(a: argparse.Namespace) -> int:
    for c in QualxSearch(find_qualx(a.qualx)).search(a.pattern, a.elements):
        print(f"{c.card_id}\t{c.formula}\t{c.space_group}\t{c.name}")
    return 0


def cmd_demo(a: argparse.Namespace) -> int:
    a.out.mkdir(parents=True, exist_ok=True)
    mix = simulate_powder({DEFAULT_REFS / "LiF.cif": 0.3, DEFAULT_REFS / "NaCl.cif": 0.7})
    (write_xrdml if a.xrdml else write_xy)(mix, a.out / f"mix_LiF30_NaCl70.{'xrdml' if a.xrdml else 'xy'}")
    write_xy(simulate_scan(44.95), a.out / "LiF_002.xy")
    print(f"wrote synthetic LiF/NaCl 30:70 powder and LiF 002 scan to {a.out}")
    return 0
