"""Rietveld refinement and weight fractions via the GSAS-II scripting API."""

import contextlib
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from xrd_practical.adapters.gsas_env import load_gsas
from xrd_practical.adapters.report_out.plots import plot_rietveld
from xrd_practical.domain.models import Pattern, Quantity

# Refinement ladder: each step adds parameters on top of the previous ones.
STEPS: tuple[dict, ...] = (
    {"set": {"Background": {"type": "chebyschev-1", "no. coeffs": 6, "refine": True}}},
    {"set": {"Sample Parameters": ["Shift"]}, "phases_set": {"Cell": True}},
    {"set": {"Instrument Parameters": ["U", "V", "W"]}},
)


class GsasRefiner:
    """Multi-phase Rietveld fit of a powder pattern against CIF files in `refs_dir`."""

    def __init__(self, refs_dir: Path, instprm: Path):
        if not instprm.exists():
            raise FileNotFoundError(f"instrument parameter file not found: {instprm}")
        self._refs = refs_dir.resolve()
        self._instprm = instprm.resolve()

    def refine(
        self, pattern: Pattern, phases: Sequence[str], workdir: Path
    ) -> tuple[list[Quantity], float, float | None]:
        """Runs GSAS-II inside workdir (its Fortran scratch files land there), console output to gsas2.log."""
        workdir = workdir.resolve()
        workdir.mkdir(parents=True, exist_ok=True)
        log = (workdir / "gsas2.log").open("w", encoding="utf-8")
        with log, contextlib.redirect_stdout(log), contextlib.chdir(workdir):
            return self._refine(pattern, phases, workdir)

    def _refine(
        self, pattern: Pattern, phases: Sequence[str], workdir: Path
    ) -> tuple[list[Quantity], float, float | None]:
        if not phases:
            raise ValueError("Rietveld needs at least one phase")
        g2 = load_gsas()
        data = workdir / f"{pattern.name}.xye"
        sigma = np.sqrt(np.clip(pattern.counts, 1, None))
        np.savetxt(data, np.column_stack([pattern.two_theta, pattern.counts, sigma]), fmt="%.5f")
        proj = g2.G2Project(newgpx=str(workdir / f"{pattern.name}.gpx"))
        hist = proj.add_powder_histogram(str(data), str(self._instprm), fmthint="xye")
        for name in phases:
            cif = self._refs / f"{name}.cif"
            if not cif.exists():
                raise FileNotFoundError(f"no reference CIF for phase {name!r} in {self._refs}")
            proj.add_phase(str(cif), phasename=name, histograms=[hist])
        hist.data["Sample Parameters"]["Scale"][1] = False  # phase fractions carry the scale
        proj.set_Controls("cycles", 10)
        for phase in proj.phases():
            phase.set_HAP_refinements({"Scale": True}, histograms=[hist])
        for step in STEPS:
            proj.do_refinements([step])
        stats = hist.data["data"][0]
        wr = float(stats["wR"])
        gof = float(stats["wR"] / stats["wRmin"]) if stats.get("wRmin") else None
        x, yobs, ycalc = (np.asarray(hist.getdata(k)) for k in ("x", "yobs", "ycalc"))
        refl = {name: [float(t) for t in hist.reflections()[name]["RefList"][:, 5]] for name in phases}
        plot_rietveld(x, yobs, ycalc, refl, pattern.name, wr, workdir / "rietveld_fit.png", gof)
        return _quantities(hist.ComputeMassFracs(), phases), wr, gof


def _quantities(fracs: dict[str, tuple[float, float]], phases: Sequence[str]) -> list[Quantity]:
    missing = [p for p in phases if p not in fracs]
    if missing:
        raise RuntimeError(f"GSAS-II returned no mass fraction for {missing}")
    return [Quantity(phase=p, weight_percent=100 * fracs[p][0], sigma=100 * fracs[p][1]) for p in phases]
