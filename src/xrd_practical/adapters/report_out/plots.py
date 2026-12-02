"""Report-ready figures (PNG, 300 dpi): boxed axes, Times New Roman, bold axis titles, italic symbols."""

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

from xrd_practical.domain.models import Pattern, PowderResult, ReferencePhase, ScanFit  # noqa: E402

# Validated categorical order (blue, orange, aqua, yellow, magenta, green, violet, red); fixed, never cycled.
SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
BLACK, GREY = "#000000", "#6b6b6b"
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


def _times_available() -> bool:
    return any(f.name == "Times New Roman" for f in font_manager.fontManager.ttflist)


def _style() -> dict:
    serif = ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"]
    math = (
        {
            "mathtext.fontset": "custom",
            "mathtext.rm": "Times New Roman",
            "mathtext.it": "Times New Roman:italic",
            "mathtext.bf": "Times New Roman:bold",
            "mathtext.bfit": "Times New Roman:italic:bold",
            "mathtext.sf": "Times New Roman",
            "mathtext.cal": "Times New Roman",
            "mathtext.tt": "Times New Roman",
        }
        if _times_available()
        else {"mathtext.fontset": "stix"}
    )
    return {
        "font.family": "serif",
        "font.serif": serif,
        "font.size": 10,
        **math,
        "axes.edgecolor": BLACK,
        "axes.linewidth": 1.0,
        "axes.labelcolor": BLACK,
        "axes.labelweight": "bold",
        "axes.labelsize": 11,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "xtick.color": BLACK,
        "ytick.color": BLACK,
        "xtick.labelcolor": BLACK,
        "ytick.labelcolor": BLACK,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": False,
        "ytick.right": False,
        "xtick.major.size": 4,
        "ytick.major.size": 4,
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    }


def _label(ax: plt.Axes, text: str, headroom: float = 1.15) -> None:
    """Top-left annotation; the y-range is stretched so the text never sits on a peak."""
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, lo + (hi - lo) * headroom)
    ax.text(0.03, 0.96, text, transform=ax.transAxes, va="top", ha="left", fontsize=9, color=BLACK)


def plot_scan(fit: ScanFit, pattern: Pattern, path: Path) -> None:
    with plt.rc_context(_style()):
        fig, ax = plt.subplots(figsize=(4.2, 3.2))
        x = np.linspace(pattern.two_theta.min(), pattern.two_theta.max(), 400)
        sig = fit.fwhm / (2 * np.sqrt(2 * np.log(2)))
        base = float(np.min(pattern.counts))
        ax.axvspan(fit.center - fit.fwhm / 2, fit.center + fit.fwhm / 2, color=SERIES[0], alpha=0.10, lw=0)
        ax.plot(
            x,
            base + fit.height * np.exp(-0.5 * ((x - fit.center) / sig) ** 2),
            color=SERIES[0],
            lw=1.6,
            label="Gaussian fit",
        )
        ax.plot(pattern.two_theta, pattern.counts, "o", ms=4.5, mfc="white", mec=BLACK, mew=1.0, label="Measured")
        lines = [display_name(pattern.name), rf"$2\theta$ = {fit.center:.3f}°", f"FWHM = {fit.fwhm:.3f}°"]
        if fit.a is not None and fit.a_err is not None:
            lines.append(rf"$a$ = {fit.a:.4f} ± {fit.a_err:.4f} Å")
        _label(ax, "\n".join(lines), headroom=1.2)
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


def _ticks(ax: plt.Axes, positions: Mapping[str, Sequence[float]], labels: Mapping[str, str]) -> None:
    rows = len(positions)
    for i, (name, xs) in enumerate(positions.items()):
        ax.vlines(xs, rows - i - 0.8, rows - i - 0.2, color=SERIES[i % len(SERIES)], lw=1.2, label=labels[name])
    ax.set_yticks([])
    ax.set_ylim(0, max(rows, 1))
    ax.tick_params(axis="y", which="both", left=False, right=False)


def _with_ticks(rows: int, height: float) -> tuple[plt.Figure, plt.Axes, plt.Axes]:
    fig, (ax, tk) = plt.subplots(
        2,
        1,
        figsize=(6.4, height + 0.22 * rows),
        sharex=True,
        gridspec_kw={"height_ratios": [4, 0.3 * max(rows, 1)], "hspace": 0},
    )
    ax.tick_params(labelbottom=False)
    return fig, ax, tk


def plot_powder(result: PowderResult, pattern: Pattern, refs: Sequence[ReferencePhase], path: Path) -> None:
    """Pattern on top; one tick row per identified phase (calculated Kα1 positions) below."""
    by_name = {r.name: r for r in refs}
    lo, hi = max(float(pattern.two_theta.min()), POWDER_RANGE[0]), min(float(pattern.two_theta.max()), POWDER_RANGE[1])
    pos = {m.name: [t for t in by_name[m.name].two_theta if lo <= t <= hi] for m in result.matches}
    labels = {n: formula_text(n if n == by_name[n].formula else f"{n} ({by_name[n].formula})") for n in pos}
    with plt.rc_context(_style()):
        fig, ax, tk = _with_ticks(len(pos), 3.4)
        ax.plot(pattern.two_theta, pattern.counts, color=BLACK, lw=0.8)
        ax.set_ylabel(Y_LABEL)
        _label(ax, display_name(pattern.name), headroom=1.12)
        _ticks(tk, pos, labels)
        _flush_x(tk, pattern.two_theta)
        tk.set_xlabel(X_LABEL)
        if pos:
            ax.legend(*tk.get_legend_handles_labels(), loc="upper right")
        fig.savefig(path)
        plt.close(fig)


def plot_rietveld(
    x: np.ndarray,
    yobs: np.ndarray,
    ycalc: np.ndarray,
    reflections: Mapping[str, Sequence[float]],
    title: str,
    wr: float,
    path: Path,
) -> None:
    """Observed (points), calculated (line), difference (below) and reflection ticks for each phase."""
    with plt.rc_context(_style()):
        fig, ax, tk = _with_ticks(len(reflections), 3.8)
        ax.plot(x, yobs, "o", ms=1.4, mfc="none", mec=BLACK, mew=0.5, label="Observed")
        ax.plot(x, ycalc, color=SERIES[0], lw=1.0, label="Calculated")
        offset = float(np.min(yobs)) - 0.12 * float(np.ptp(yobs))
        ax.plot(x, yobs - ycalc + offset, color=GREY, lw=0.7, label="Difference")
        ax.set_ylabel(Y_LABEL)
        _label(ax, f"{display_name(title)}\n$R_\\mathrm{{wp}}$ = {wr:.2f}%", headroom=1.3)
        _ticks(tk, reflections, {n: formula_text(n) for n in reflections})
        _flush_x(tk, x)
        handles, names = ax.get_legend_handles_labels()
        extra = tk.get_legend_handles_labels()
        ax.legend(handles + extra[0], names + extra[1], loc="upper right")
        tk.set_xlabel(X_LABEL)
        fig.savefig(path)
        plt.close(fig)
