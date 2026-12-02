"""Search-match of observed peaks against calculated reference patterns. Pure functions."""

from collections.abc import Sequence

from xrd_practical.domain.bragg import ka2_position
from xrd_practical.domain.models import Peak, PhaseMatch, ReferencePhase

Line = tuple[float, float]  # (2θ, relative intensity 0-100)


def _nearest(peaks: Sequence[Peak], tth: float, tol: float) -> Peak | None:
    best = min(peaks, key=lambda p: abs(p.two_theta - tth), default=None)
    return best if best is not None and abs(best.two_theta - tth) <= tol else None


def _area(peak: Peak) -> float:
    return peak.height * peak.fwhm if peak.fwhm else peak.height


def strong_lines(ref: ReferencePhase, window: tuple[float, float], min_rel: float = 15.0) -> list[Line]:
    pairs = zip(ref.two_theta, ref.intensity, strict=True)
    return [(t, i) for t, i in pairs if i >= min_rel and window[0] <= t <= window[1]]


def match_phase(
    peaks: Sequence[Peak], ref: ReferencePhase, window: tuple[float, float], tol: float = 0.2
) -> PhaseMatch:
    """Score = share of the reference's strong-line intensity (inside `window`) that has an observed peak."""
    lines = strong_lines(ref, window)
    if not lines:
        return PhaseMatch(ref.name, 0.0, 0, 0, float("nan"), 0.0)
    found = [(t, i, _nearest(peaks, t, tol)) for t, i in lines]
    total = sum(i for _, i in lines)
    hit = sum(i for _, i, p in found if p is not None)
    strongest_tth, _, strongest = max(found, key=lambda f: f[1])
    return PhaseMatch(
        ref.name,
        hit / total,
        sum(p is not None for *_, p in found),
        len(lines),
        strongest_tth,
        _area(strongest) if strongest is not None else 0.0,
    )


def identify(
    peaks: Sequence[Peak],
    refs: Sequence[ReferencePhase],
    window: tuple[float, float],
    tol: float = 0.2,
    min_score: float = 0.7,
) -> list[PhaseMatch]:
    """Phases whose strongest line is observed and whose strong lines are mostly present, best first."""
    matches = [match_phase(peaks, r, window, tol) for r in refs]
    ok = [m for m in matches if m.score >= min_score and m.observed_intensity > 0]
    return sorted(ok, key=lambda m: m.score, reverse=True)


def scaled_intensity(
    peaks: Sequence[Peak],
    ref: ReferencePhase,
    others: Sequence[ReferencePhase],
    window: tuple[float, float],
    tol: float = 0.2,
    clearance: float = 1.0,
) -> float:
    """Observed intensity of the phase's 100 % line, inferred from its strongest line free of overlap.

    Uses I_obs(hkl) / (I_rel(hkl) / 100) on the most intense reference line with no line of another
    phase within `clearance` degrees (generalised RIR). Returns 0 if no such line is observed.
    """
    foreign = [t for r in others for t, _ in strong_lines(r, window, min_rel=5.0)]
    for t, rel in sorted(strong_lines(ref, window), key=lambda line: -line[1]):
        if any(abs(t - f) < clearance for f in foreign):
            continue
        peak = _nearest(peaks, t, tol)
        if peak is not None:
            return _area(peak) / (rel / 100)
    return 0.0


def unexplained(
    peaks: Sequence[Peak], refs: Sequence[ReferencePhase], tol: float = 0.2, min_rel: float = 0.05
) -> list[Peak]:
    """Observed peaks (≥ min_rel of the strongest) not near any Kα1 or Kα2 line of the given phases."""
    if not peaks:
        return []
    floor = min_rel * max(p.height for p in peaks)
    lines = [t for r in refs for t in r.two_theta]
    lines += [t2 for t in lines if (t2 := ka2_position(t)) is not None]
    return [p for p in peaks if p.height >= floor and not any(abs(p.two_theta - t) <= tol for t in lines)]
