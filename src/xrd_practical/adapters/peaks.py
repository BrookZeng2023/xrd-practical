"""Background subtraction (pybaselines) and peak search (scipy)."""

import numpy as np
from pybaselines import Baseline
from scipy.signal import find_peaks, peak_widths

from xrd_practical.domain.bragg import doublet_window
from xrd_practical.domain.models import Pattern, Peak


def subtract_background(pattern: Pattern) -> np.ndarray:
    """Counts above a smooth baseline (SNIP), clipped at zero."""
    step = float(np.median(np.diff(pattern.two_theta)))
    half_window = max(3, int(round(1.5 / step)))  # ~1.5° window, wider than any peak here
    baseline, _ = Baseline(pattern.two_theta).snip(pattern.counts, max_half_window=half_window, decreasing=True)
    return np.clip(pattern.counts - baseline, 0, None)


def _integrate(x: np.ndarray, net: np.ndarray, centre: float, width: float) -> float | None:
    """Trapezoidal integration including interpolated endpoints, with no extrapolation."""
    lo, hi = doublet_window(centre, width)
    if lo < x[0] or hi > x[-1]:
        return None
    points = np.r_[lo, x[(x > lo) & (x < hi)], hi]
    return float(np.trapezoid(np.interp(points, x, net), points))


class ScipyPeakFinder:
    """Peaks at least `min_rel` of the strongest and `snr` times the noise above background."""

    def __init__(self, min_rel: float = 0.01, snr: float = 5.0):
        self._min_rel = min_rel
        self._snr = snr

    def find(self, pattern: Pattern) -> list[Peak]:
        net = subtract_background(pattern)
        noise = float(np.median(np.abs(np.diff(net)))) * 1.4826 or 1.0
        height = max(self._min_rel * float(net.max()), self._snr * noise)
        idx, _ = find_peaks(net, height=height, prominence=height)
        if idx.size == 0:
            return []
        step = float(np.median(np.diff(pattern.two_theta)))
        widths = peak_widths(net, idx, rel_height=0.5)[0] * step
        return [
            Peak(
                two_theta=float(pattern.two_theta[i]),
                height=float(net[i]),
                fwhm=float(w),
                doublet_area=_integrate(pattern.two_theta, net, float(pattern.two_theta[i]), float(w)),
            )
            for i, w in zip(idx, widths, strict=True)
        ]
