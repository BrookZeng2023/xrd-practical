"""Result types shared by every layer."""

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class Pattern:
    """A 1-D diffraction pattern: 2θ in degrees against counts."""

    name: str
    two_theta: np.ndarray
    counts: np.ndarray

    def __post_init__(self) -> None:
        if self.two_theta.shape != self.counts.shape or self.two_theta.size < 3:
            raise ValueError(f"{self.name}: need at least 3 matching (2θ, counts) points")


@dataclass(frozen=True)
class Peak:
    two_theta: float
    height: float
    fwhm: float | None = None
    doublet_area: float | None = None


@dataclass(frozen=True)
class ReferencePhase:
    """Calculated stick pattern of one candidate phase, normalised so the strongest line is 100."""

    name: str
    formula: str
    two_theta: tuple[float, ...]
    intensity: tuple[float, ...]
    hkl: tuple[str, ...]
    rir: float  # I/Ic against corundum


@dataclass(frozen=True)
class PhaseMatch:
    name: str
    score: float  # fraction of the phase's strong lines found in the pattern
    matched: int
    expected: int
    strongest_two_theta: float
    observed_intensity: float  # height x FWHM proxy for matching only


@dataclass(frozen=True)
class ScanFit:
    """Single-crystal peak scan fitted with a profile function."""

    name: str
    hkl: tuple[int, int, int] | None
    center: float
    center_err: float
    fwhm: float
    height: float
    a: float | None = None
    a_err: float | None = None


@dataclass(frozen=True)
class Quantity:
    phase: str
    weight_percent: float
    sigma: float | None = None


@dataclass(frozen=True)
class RirLine:
    phase: str
    hkl: str
    reference_two_theta: float
    observed: Peak
    relative_intensity: float
    rir: float
    scaled_intensity: float


@dataclass
class PowderResult:
    name: str
    peaks: list[Peak]
    matches: list[PhaseMatch]
    rir: list[Quantity]
    rietveld: list[Quantity] = field(default_factory=list)
    rietveld_wr: float | None = None
    rietveld_gof: float | None = None
    notes: list[str] = field(default_factory=list)
    rir_lines: list[RirLine] = field(default_factory=list)


@dataclass(frozen=True)
class Candidate:
    """A database card proposed by an external search-match program (e.g. QualX3 + COD)."""

    card_id: str
    name: str
    formula: str
    space_group: str
