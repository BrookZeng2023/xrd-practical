"""Calculated stick patterns and I/Ic from CIF files, via pymatgen."""

from collections.abc import Sequence
from functools import cached_property
from pathlib import Path

from pymatgen.analysis.diffraction.xrd import XRDCalculator
from pymatgen.core import Structure

from xrd_practical.domain.models import ReferencePhase

CORUNDUM = "corundum"


def _integrated_strongest(structure: Structure, calc: XRDCalculator) -> float:
    """Strongest-line intensity per unit mass of phase (arbitrary but common scale).

    Unscaled pymatgen intensities are per unit cell (|F|^2 x multiplicity x Lp). Diffracted
    intensity from a weight fraction w scales as I_cell / (V_cell * M_cell), so I/Ic is the
    ratio of that quantity for the phase and for corundum.
    """
    pattern = calc.get_pattern(structure, scaled=False, two_theta_range=(5, 120))
    return float(max(pattern.y)) / (float(structure.volume) * float(structure.composition.weight))


class CifLibrary:
    """Reference phases from `<name>.cif` files in a directory; RIR is computed against corundum."""

    def __init__(self, directory: Path, wavelength: str = "CuKa1", two_theta_range: tuple[float, float] = (10, 90)):
        self._dir = directory
        self._calc = XRDCalculator(wavelength=wavelength)
        self._range = two_theta_range
        if not (directory / f"{CORUNDUM}.cif").exists():
            raise FileNotFoundError(f"{directory}: corundum.cif is required to compute I/Ic")

    @cached_property
    def _corundum(self) -> float:
        return _integrated_strongest(Structure.from_file(self._dir / f"{CORUNDUM}.cif"), self._calc)

    def phases(self) -> Sequence[ReferencePhase]:
        return [self._load(p) for p in sorted(self._dir.glob("*.cif")) if p.stem != CORUNDUM]

    def _load(self, path: Path) -> ReferencePhase:
        s = Structure.from_file(path)
        pat = self._calc.get_pattern(s, two_theta_range=self._range)
        hkl = tuple("".join(str(i) for i in h[0]["hkl"]) for h in pat.hkls)
        return ReferencePhase(
            name=path.stem,
            formula=s.composition.reduced_formula,
            two_theta=tuple(float(x) for x in pat.x),
            intensity=tuple(float(y) for y in pat.y),
            hkl=hkl,
            rir=_integrated_strongest(s, self._calc) / self._corundum,
        )
