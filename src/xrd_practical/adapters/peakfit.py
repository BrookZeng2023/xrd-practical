"""Profile fit of a single-crystal peak scan, via lmfit."""

import numpy as np
from lmfit.models import GaussianModel, LinearModel

from xrd_practical.domain.models import Pattern


class LmfitScanFitter:
    """Gaussian on a linear background.

    The practical's scans have ~11 points (±2.5° in 0.5° steps), too few to fix a
    pseudo-Voigt mixing parameter, so a Gaussian is used.
    """

    def fit(self, pattern: Pattern) -> tuple[float, float, float, float]:
        x, y = pattern.two_theta, pattern.counts
        if x.size < 5:
            raise ValueError(f"{pattern.name}: need at least 5 points to fit a peak")
        model = GaussianModel(prefix="p_") + LinearModel(prefix="b_")
        params = model.make_params()
        i = int(np.argmax(y))
        base = float(min(y[0], y[-1]))
        params["p_center"].set(value=float(x[i]), min=float(x[0]), max=float(x[-1]))
        params["p_sigma"].set(value=max(float(np.ptp(x)) / 10, 1e-3), min=1e-4)
        params["p_amplitude"].set(value=max(float(y[i]) - base, 1.0) * float(np.ptp(x)) / 4, min=0)
        params["b_slope"].set(value=0.0)
        params["b_intercept"].set(value=base)
        result = model.fit(y, params, x=x)
        if not result.success:
            raise RuntimeError(f"{pattern.name}: peak fit did not converge ({result.message})")
        p = result.params
        err = p["p_center"].stderr
        return (
            float(p["p_center"].value),
            float(err) if err is not None else float("nan"),
            float(p["p_fwhm"].value),
            float(p["p_height"].value),
        )
