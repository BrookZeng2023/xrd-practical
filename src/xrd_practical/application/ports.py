"""Interfaces the use cases depend on; adapters implement them."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from xrd_practical.domain.models import Pattern, Peak, PowderResult, Quantity, ReferencePhase, ScanFit


class PatternReader(Protocol):
    def read(self, path: Path) -> Pattern: ...


class ReferenceLibrary(Protocol):
    def phases(self) -> Sequence[ReferencePhase]: ...


class PeakFinder(Protocol):
    def find(self, pattern: Pattern) -> list[Peak]: ...


class ScanFitter(Protocol):
    def fit(self, pattern: Pattern) -> tuple[float, float, float, float]:
        """Return (center, center_err, fwhm, height)."""
        ...


class Refiner(Protocol):
    def refine(
        self, pattern: Pattern, phases: Sequence[str], workdir: Path
    ) -> tuple[list[Quantity], float, float | None]:
        """Rietveld weight percentages, wR (%) and GOF for the named reference phases."""
        ...


class ResultWriter(Protocol):
    def write_scan(self, fit: ScanFit, pattern: Pattern, out: Path) -> None: ...

    def write_powder(
        self, result: PowderResult, pattern: Pattern, refs: Sequence[ReferencePhase], out: Path
    ) -> None: ...

    def write_summary(self, scans: Sequence[ScanFit], powders: Sequence[PowderResult], out: Path) -> None: ...
