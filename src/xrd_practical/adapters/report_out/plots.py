"""Report-ready figures (PNG, 300 dpi) following docs/figure-style.md."""

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from xrd_practical.adapters.report_out.style import (
    BLACK,
    COLUMN_MM,
    GREY,
    LINE_PT,
    MARKER_PT,
    PAGE_MM,
    SERIES,
    mm_inch,
    rc,
)
from xrd_practical.domain.models import Pattern, PowderResult, ReferencePhase, ScanFit

X_LABEL = r"$\mathbfit{2\theta}$ (°)"
Y_LABEL = "Intensity (counts)"
POWDER_RANGE = (20.0, 90.0)  # every powder figure shares this 2θ window (clipped to the data)
_SUBSCRIPT = re.compile(r"([A-Z][a-z]?|\))(\d+(?:\.\d+)?)")


def formula_text(text: str) -> str:
    """Element counts as real subscripts: Al2O3 -> Al$_{2}$O$_{3}$."""
    return _SUBSCRIPT.sub(r"\1$_{\2}$", text.replace("$", r"\$"))


def display_name(stem: str) -> str:
    """File stem as figure text: no underscores, hkl in brackets, numbers after elements as subscripts."""
    words = [w for w in re.split(r"[_\s]+", stem) if w]
    return " ".join(f"({w})" if re.fullmatch(r"\d{3}", w) else formula_text(w) for w in words)


def _label(ax: plt.Axes, text: str, headroom: float = 1.15) -> None:
    """Top-left annotation; the y-range is stretched so the text never sits on a peak."""
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, lo + (hi - lo) * headroom)
    ax.text(0.03, 0.96, text, transform=ax.transAxes, va="top", ha="left", fontsize=9, color=BLACK)


def plot_scan(fit: ScanFit, pattern: Pattern, path: Path, width_mm: float = COLUMN_MM) -> None:
    with plt.rc_context(rc()):
        fig, ax = plt.subplots(figsize=mm_inch(width_mm, width_mm * 0.82))
        x = np.linspace(pattern.two_theta.min(), pattern.two_theta.max(), 400)
        sig = fit.fwhm / (2 * np.sqrt(2 * np.log(2)))
        base = float(np.min(pattern.counts))
        ax.axvspan(fit.center - fit.fwhm / 2, fit.center + fit.fwhm / 2, color=SERIES[0], alpha=0.10, lw=0)
        ax.plot(
            x,
            base + fit.height * np.exp(-0.5 * ((x - fit.center) / sig) ** 2),
            color=SERIES[0],
            lw=1.4,
            label="Gaussian fit",
        )
        ax.plot(
            pattern.two_theta,
            pattern.counts,
            "o",
            ms=3.2,
            mfc="white",
            mec=BLACK,
            mew=0.8,
            label="Measured",
            clip_on=False,
        )
        lines = [display_name(pattern.name), rf"$2\theta$ = {fit.center:.3f}°", f"FWHM = {fit.fwhm:.3f}°"]
        if fit.a is not None and fit.a_err is not None:
            lines.append(rf"$a$ = {fit.a:.4f} ± {fit.a_err:.4f} Å")
        _label(ax, "\n".join(lines), headroom=1.45)  # four lines of text must not meet the peak
        ax.set(xlabel=X_LABEL, ylabel=Y_LABEL)
        _flush_x(ax, pattern.two_theta, window=None)
        ax.legend(loc="upper right")
        fig.savefig(path)
        plt.close(fig)


def _flush_x(ax: plt.Axes, x: np.ndarray, window: tuple[float, float] | None = POWDER_RANGE) -> None:
    """Axis starts and ends exactly at the data (inside `window`), no side margins."""
    lo, hi = float(np.min(x)), float(np.max(x))
    if window:
        lo, hi = max(lo, window[0]), min(hi, window[1])
    ax.set_xlim(lo, hi)


def _ticks(ax: plt.Axes, positions: Mapping[str, Sequence[float]]) -> None:
    """One tick row per phase, named on the right so identity is not colour-alone."""
    rows = len(positions)
    ax.set_yticks([])
    ax.set_ylim(0, max(rows, 1))
    ax.tick_params(axis="y", which="both", left=False, right=False)
    for i, (name, xs) in enumerate(positions.items()):
        y = rows - i - 0.5
        ax.vlines(xs, y - 0.3, y + 0.3, color=SERIES[i % len(SERIES)], lw=1.2)
        ax.text(0.995, y, name, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7, color=BLACK)


def _with_ticks(rows: int) -> tuple[plt.Figure, plt.Axes, plt.Axes]:
    fig, (ax, tk) = plt.subplots(
        2,
        1,
        figsize=mm_inch(PAGE_MM, 96 + 5.5 * max(rows, 1)),
        sharex=True,
        gridspec_kw={"height_ratios": [4, 0.3 * max(rows, 1)], "hspace": 0},
    )
    ax.tick_params(labelbottom=False)
    return fig, ax, tk


def plot_powder(result: PowderResult, pattern: Pattern, refs: Sequence[ReferencePhase], path: Path) -> None:
    """Pattern on top; one named tick row per identified phase (calculated Kα1 positions) below."""
    by_name = {r.name: r for r in refs}
    lo = max(float(pattern.two_theta.min()), POWDER_RANGE[0])
    hi = min(float(pattern.two_theta.max()), POWDER_RANGE[1])
    pos = {m.name: [t for t in by_name[m.name].two_theta if lo <= t <= hi] for m in result.matches}
    labels = {n: formula_text(n if n == by_name[n].formula else f"{n} ({by_name[n].formula})") for n in pos}
    with plt.rc_context(rc()):
        fig, ax, tk = _with_ticks(len(pos))
        ax.plot(pattern.two_theta, pattern.counts, color=BLACK, lw=LINE_PT)
        ax.set_ylabel(Y_LABEL)
        _label(ax, display_name(pattern.name), headroom=1.12)
        _ticks(tk, {labels[k]: v for k, v in pos.items()})
        _flush_x(tk, pattern.two_theta)
        tk.set_xlabel(X_LABEL)
        fig.savefig(path)
        plt.close(fig)


def rietveld_caption(title: str, wr: float, gof: float | None) -> str:
    text = f"{display_name(title)}\n$R_\\mathrm{{wp}}$ = {wr:.2f}%"
    return text + (f", GOF = {gof:.2f}" if gof is not None else "")


def plot_rietveld(
    x: np.ndarray,
    yobs: np.ndarray,
    ycalc: np.ndarray,
    reflections: Mapping[str, Sequence[float]],
    title: str,
    wr: float,
    path: Path,
    gof: float | None = None,
) -> None:
    """Observed (points), calculated (line), difference (below) and named reflection rows per phase."""
    with plt.rc_context(rc()):
        fig, ax, tk = _with_ticks(len(reflections))
        ax.plot(x, yobs, "o", ms=MARKER_PT, mfc="none", mec=BLACK, mew=0.45, label="Observed")
        ax.plot(x, ycalc, color=SERIES[0], lw=LINE_PT, label="Calculated")
        offset = float(np.min(yobs)) - 0.12 * float(np.ptp(yobs))
        ax.plot(x, yobs - ycalc + offset, color=GREY, lw=0.6, label="Difference")
        ax.set_ylabel(Y_LABEL)
        _label(ax, rietveld_caption(title, wr, gof), headroom=1.3)
        _ticks(tk, reflections)
        _flush_x(tk, x)
        ax.legend(loc="upper right")
        tk.set_xlabel(X_LABEL)
        fig.savefig(path)
        plt.close(fig)
