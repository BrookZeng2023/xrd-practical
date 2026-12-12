"""Search-match of observed peaks against calculated reference patterns. Pure functions."""

from collections.abc import Sequence
from math import isfinite

from xrd_practical.domain.bragg import doublet_window, ka2_position
from xrd_practical.domain.models import Peak, PhaseMatch, ReferencePhase, RirLine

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


def _separated(t: float, peak: Peak, f: float, other: Peak | None, clearance: float | None) -> bool:
    """One measured peak cannot count for two phases, even with a fixed clearance."""
    if peak == other:
        return False
    if clearance is not None:
        return abs(t - f) >= clearance
    w, v = peak.fwhm, other.fwhm if other else None
    if not (w and v and other and isfinite(w) and isfinite(v) and w > 0 and v > 0):
        return abs(t - f) >= max(1.0, 3 * (w or 0), 3 * (v or 0))
    for left, right in ((t, f), (peak.two_theta, other.two_theta)):
        lo, hi = doublet_window(left, w)
        start, end = doublet_window(right, v)
        if lo <= end and start <= hi:
            return False
    return True


def select_rir_line(
    peaks: Sequence[Peak],
    ref: ReferencePhase,
    others: Sequence[ReferencePhase],
    window: tuple[float, float],
    tol: float = 0.2,
    clearance: float | None = None,
) -> RirLine | None:
    """Pick the strongest resolved line and retain the actual inputs to quantification."""
    foreign = [(f, _nearest(peaks, f, tol)) for r in others for f, _ in strong_lines(r, window, min_rel=5.0)]
    for t, rel in sorted(strong_lines(ref, window), key=lambda line: -line[1]):
        peak = _nearest(peaks, t, tol)
        if peak is None or not all(_separated(t, peak, f, other, clearance) for f, other in foreign):
            continue
        if clearance is None and peak.fwhm:
            lo, hi = doublet_window(peak.two_theta, peak.fwhm)
            if lo < window[0] or hi > window[1]:
                continue
        hkl = ref.hkl[ref.two_theta.index(t)]
        area = peak.doublet_area if clearance is None and peak.doublet_area is not None else _area(peak)
        return RirLine(ref.name, hkl, t, peak, rel, ref.rir, area / (rel / 100))
    return None


def scaled_intensity(
    peaks: Sequence[Peak],
    ref: ReferencePhase,
    others: Sequence[ReferencePhase],
    window: tuple[float, float],
    tol: float = 0.2,
    clearance: float | None = None,
) -> float:
    """Equivalent strongest-line intensity. Explicit clearance selects legacy fixed-gap, height × width mode."""
    line = select_rir_line(peaks, ref, others, window, tol, clearance)
    return line.scaled_intensity if line else 0.0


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
