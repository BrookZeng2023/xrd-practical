"""Synthetic powder patterns and peak scans with known answers, for self-tests and demos."""

from collections.abc import Mapping
from pathlib import Path

import numpy as np
from pymatgen.analysis.diffraction.xrd import XRDCalculator
from pymatgen.core import Structure

from xrd_practical.domain.bragg import CU_KA1, CU_KA2, d_from_two_theta, two_theta
from xrd_practical.domain.models import Pattern


def _sigma_deg(tth: float, uvw: tuple[float, float, float]) -> float:
    """Gaussian sigma (degrees) from Caglioti U, V, W in centidegrees^2, as GSAS-II defines them."""
    t = np.tan(np.radians(tth / 2))
    u, v, w = uvw
    return float(np.sqrt(max(u * t * t + v * t + w, 1e-6))) / 100


def simulate_powder(
    cifs: Mapping[Path, float],
    two_theta_range: tuple[float, float] = (20.0, 90.0),
    step: float = 0.02,
    uvw: tuple[float, float, float] = (4.0, -2.0, 8.0),
    total_counts: float = 2.0e6,
    background: float = 50.0,
    seed: int = 0,
) -> Pattern:
    """Mixture pattern: weight fraction w of each CIF, Cu Ka1+Ka2 (2:1), Gaussian peaks, Poisson noise."""
    x = np.arange(two_theta_range[0], two_theta_range[1] + step / 2, step)
    y = np.zeros_like(x)
    calc = XRDCalculator(wavelength=CU_KA1)
    for cif, weight in cifs.items():
        s = Structure.from_file(cif)
        pat = calc.get_pattern(s, scaled=False, two_theta_range=(two_theta_range[0] - 2, two_theta_range[1] + 2))
        per_mass = weight / (float(s.volume) * float(s.composition.weight))
        for tth, inten in zip(pat.x, pat.y, strict=True):
            for lam, frac in ((CU_KA1, 1.0), (CU_KA2, 0.5)):
                try:
                    centre = two_theta(d_from_two_theta(tth, CU_KA1), lam)
                except ValueError:
                    continue
                sig = _sigma_deg(centre, uvw)
                y += per_mass * inten * frac * np.exp(-0.5 * ((x - centre) / sig) ** 2) / (sig * np.sqrt(2 * np.pi))
    y *= total_counts * step / y.sum()
    rng = np.random.default_rng(seed)
    return Pattern(name="synthetic", two_theta=x, counts=rng.poisson(y + background).astype(float))


def simulate_scan(
    centre: float,
    fwhm: float = 0.6,
    height: float = 5000.0,
    half_range: float = 2.5,
    step: float = 0.5,
    background: float = 30.0,
    seed: int = 0,
) -> Pattern:
    """Coarse single-crystal 2θ scan like the practical's (±2.5° in 0.5° steps by default)."""
    x = np.arange(centre - half_range, centre + half_range + step / 2, step) + 0.13  # off-grid peak
    sig = fwhm / (2 * np.sqrt(2 * np.log(2)))
    y = background + height * np.exp(-0.5 * ((x - centre) / sig) ** 2)
    rng = np.random.default_rng(seed)
    return Pattern(name="scan", two_theta=x, counts=rng.poisson(y).astype(float))


def write_xy(pattern: Pattern, path: Path) -> Path:
    np.savetxt(path, np.column_stack([pattern.two_theta, pattern.counts]), fmt="%.4f", header="2theta counts")
    return path


XRDML = """<?xml version="1.0" encoding="UTF-8"?>
<xrdMeasurements xmlns="http://www.xrdml.com/XRDMeasurement/1.5" status="Completed">
  <comment><entry>synthetic pattern written by xrd-practical</entry></comment>
  <sample type="To be analyzed"><id>{name}</id><name>{name}</name></sample>
  <xrdMeasurement measurementType="Scan" status="Completed">
    <usedWavelength intended="K-Alpha 1">
      <kAlpha1 unit="Angstrom">1.5405980</kAlpha1><kAlpha2 unit="Angstrom">1.5444260</kAlpha2>
      <kBeta unit="Angstrom">1.3922500</kBeta><ratioKAlpha2KAlpha1>0.5000</ratioKAlpha2KAlpha1>
    </usedWavelength>
    <incidentBeamPath><radius unit="mm">240.00</radius>
      <xRayTube><tension unit="kV">40</tension><current unit="mA">40</current></xRayTube>
    </incidentBeamPath>
    <scan appendNumber="0" mode="Continuous" scanAxis="Gonio" status="Completed">
      <header><startTimeStamp>2026-01-01T00:00:00</startTimeStamp><endTimeStamp>2026-01-01T01:00:00</endTimeStamp></header>
      <dataPoints>
        <positions axis="2Theta" unit="deg">
          <startPosition>{start}</startPosition><endPosition>{end}</endPosition>
        </positions>
        <commonCountingTime unit="seconds">1.00</commonCountingTime>
        <counts unit="counts">{counts}</counts>
      </dataPoints>
    </scan>
  </xrdMeasurement>
</xrdMeasurements>
"""


def write_xrdml(pattern: Pattern, path: Path) -> Path:
    """Minimal PANalytical .xrdml (equally spaced 2θ), as the lab software exports."""
    counts = " ".join(str(int(c)) for c in pattern.counts)
    text = XRDML.format(name=pattern.name, start=pattern.two_theta[0], end=pattern.two_theta[-1], counts=counts)
    path.write_text(text, encoding="utf-8")
    return path
