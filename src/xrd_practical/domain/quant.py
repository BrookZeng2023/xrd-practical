"""Reference-intensity-ratio (RIR) semi-quantification. Pure functions."""

from collections.abc import Mapping


def rir_weight_percent(heights: Mapping[str, float], rir: Mapping[str, float]) -> dict[str, float]:
    """Weight % from the strongest-peak height of each phase divided by its I/Ic.

    w_i ∝ I_i / RIR_i, normalised to 100 (Chung's matrix-flushing method).
    """
    if not heights:
        return {}
    ratios = {}
    for phase, h in heights.items():
        r = rir.get(phase)
        if r is None or r <= 0:
            raise ValueError(f"missing or non-positive RIR for {phase}")
        if h < 0:
            raise ValueError(f"negative peak height for {phase}")
        ratios[phase] = h / r
    total = sum(ratios.values())
    if total == 0:
        raise ValueError("all peak heights are zero")
    return {p: 100 * v / total for p, v in ratios.items()}


def height_ratio_percent(heights: Mapping[str, float]) -> dict[str, float]:
    """Uncalibrated estimate from raw peak heights (practical part 2.1, first bullet)."""
    total = sum(heights.values())
    if total <= 0:
        raise ValueError("all peak heights are zero")
    return {p: 100 * h / total for p, h in heights.items()}
