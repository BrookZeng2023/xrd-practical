"""Report-ready figures (PNG, 300 dpi) with matplotlib."""

from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from xrd_practical.domain.models import Pattern, PowderResult, ReferencePhase, ScanFit  # noqa: E402

# Validated categorical order (blue, orange, aqua, yellow, magenta, green, violet, red); fixed, never cycled.
SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
INK, MUTED = "#0b0b0b", "#52514e"


def _style(ax: plt.Axes, ylabel: str = "Intensity (counts)") -> None:
    ax.set_xlabel("2θ (°)")
    ax.set_ylabel(ylabel)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED)
    ax.grid(axis="y", color="#e6e5e0", linewidth=0.6)


def plot_scan(fit: ScanFit, pattern: Pattern, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(5, 3.4), dpi=300)
    x = np.linspace(pattern.two_theta.min(), pattern.two_theta.max(), 400)
    sig = fit.fwhm / (2 * np.sqrt(2 * np.log(2)))
    base = float(np.min(pattern.counts))
    ax.plot(
        x, base + fit.height * np.exp(-0.5 * ((x - fit.center) / sig) ** 2), color=SERIES[0], lw=2, label="Gaussian fit"
    )
    ax.plot(pattern.two_theta, pattern.counts, "o", ms=4, color=INK, label="Measured")
    ax.axvspan(fit.center - fit.fwhm / 2, fit.center + fit.fwhm / 2, color=SERIES[0], alpha=0.08, lw=0)
    ax.annotate(
        f"2θ = {fit.center:.3f}°\nFWHM = {fit.fwhm:.3f}°",
        xy=(0.02, 0.97),
        xycoords="axes fraction",
        va="top",
        fontsize=8,
        color=INK,
    )
    ax.set_title(pattern.name, fontsize=10, color=INK, loc="left")
    _style(ax)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def plot_powder(result: PowderResult, pattern: Pattern, refs: Sequence[ReferencePhase], path: Path) -> None:
    """Pattern on top; one tick row per identified phase below (calculated positions)."""
    names = [m.name for m in result.matches]
    rows = max(len(names), 1)
    fig, (ax, tk) = plt.subplots(
        2,
        1,
        figsize=(7, 3.6 + 0.25 * rows),
        dpi=300,
        sharex=True,
        gridspec_kw={"height_ratios": [4, 0.35 * rows], "hspace": 0.05},
    )
    ax.plot(pattern.two_theta, pattern.counts, color=INK, lw=0.8)
    ax.set_title(pattern.name, fontsize=10, color=INK, loc="left")
    _style(ax)
    ax.set_xlabel("")
    by_name = {r.name: r for r in refs}
    for i, name in enumerate(names):
        ref = by_name[name]
        lo, hi = pattern.two_theta.min(), pattern.two_theta.max()
        xs = [t for t in ref.two_theta if lo <= t <= hi]
        tk.vlines(
            xs,
            rows - i - 0.8,
            rows - i - 0.2,
            color=SERIES[i % len(SERIES)],
            lw=1.5,
            label=name if name == ref.formula else f"{name} ({ref.formula})",
        )
    tk.set_yticks([])
    tk.set_ylim(0, rows)
    for side in ("top", "right", "left"):
        tk.spines[side].set_visible(False)
    tk.set_xlabel("2θ (°)")
    if names:
        ax.legend(*tk.get_legend_handles_labels(), frameon=False, fontsize=8, loc="upper right")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def plot_rietveld(x: np.ndarray, yobs: np.ndarray, ycalc: np.ndarray, title: str, path: Path) -> None:
    """Observed, calculated and difference curves of a Rietveld fit."""
    fig, ax = plt.subplots(figsize=(7, 3.8), dpi=300)
    ax.plot(x, yobs, "o", ms=1.2, color=INK, label="Observed")
    ax.plot(x, ycalc, color=SERIES[0], lw=1, label="Calculated")
    offset = float(np.min(yobs)) - 0.1 * float(np.ptp(yobs))
    ax.plot(x, yobs - ycalc + offset, color=MUTED, lw=0.6, label="Difference")
    ax.set_title(title, fontsize=10, color=INK, loc="left")
    _style(ax)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
