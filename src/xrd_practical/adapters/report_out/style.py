"""The figure standard, in code: one place for sizes, fonts, ticks and colours.

Rules (see docs/figure-style.md): geometry and type sizes follow the Nature Portfolio
figure production spec, which is owned by `brook-infra/components/documents/brook-format`
(`standard.json`, block `figure.production`); the plotting conventions
(full frame, inward ticks, palette) are the usual Rietveld practice. Every figure in
this package goes through `rc()`, so a change here changes all of them; `check()`
guards the invariants in the tests.
"""

import matplotlib
from matplotlib import font_manager

matplotlib.use("Agg")

COLUMN_MM = 89.0  # Nature single column (figure.production.width_single_mm)
PAGE_MM = 183.0  # Nature double column; a printed page may be narrower
BASE_FONT_PT = 6.0  # figure text stays inside the 5-7 pt band at final size
LABEL_FONT_PT = 7.0  # axis titles, at the top of that band
MIN_PRINTED_PT = 5.0  # floor of the band; still >= 1.2 mm at COLUMN_MM
LINE_PT = 0.8
MARKER_PT = 3.0  # Rietveld observed points; ~1 mm across at COLUMN_MM
DPI = 300
BLACK, GREY = "#000000", "#6b6b6b"

# Validated categorical order (blue, orange, aqua, yellow, magenta, green, violet, red); fixed, never cycled.
SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")


def mm_inch(*mm: float) -> tuple[float, ...]:
    return tuple(v / 25.4 for v in mm)


def font_scale(width_mm: float) -> float:
    """Fonts are specified at COLUMN_MM; a wider figure keeps the same printed size."""
    return width_mm / COLUMN_MM


SANS_FAMILIES = ("Arial", "Helvetica", "DejaVu Sans")  # Nature: consistent sans-serif, preferably Arial or Helvetica


def _sans() -> bool:
    names = {f.name for f in font_manager.fontManager.ttflist}
    return any(n in names for n in SANS_FAMILIES)


def _math() -> dict:
    if not _sans():
        return {"mathtext.fontset": "dejavusans"}
    names = {f.name for f in font_manager.fontManager.ttflist}
    face = next(n for n in SANS_FAMILIES if n in names)
    return {
        "mathtext.fontset": "custom",
        "mathtext.rm": face,
        "mathtext.it": f"{face}:italic",
        "mathtext.bf": f"{face}:bold",
        "mathtext.bfit": f"{face}:italic:bold",
        "mathtext.sf": face,
        "mathtext.cal": face,
        "mathtext.tt": face,
    }


def rc() -> dict:
    return {
        "font.family": "sans-serif",
        "font.sans-serif": list(SANS_FAMILIES),
        "font.size": BASE_FONT_PT,
        **_math(),
        "axes.edgecolor": BLACK,
        "axes.linewidth": LINE_PT,
        "axes.labelcolor": BLACK,
        "axes.labelweight": "bold",
        "axes.labelsize": LABEL_FONT_PT,
        "axes.spines.top": True,
        "axes.spines.right": True,
        # full box, ticks only on the bottom and left sides (IUCr style)
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": False,
        "ytick.right": False,
        "xtick.color": BLACK,
        "ytick.color": BLACK,
        "xtick.labelcolor": BLACK,
        "ytick.labelcolor": BLACK,
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "xtick.minor.size": 2.0,
        "ytick.minor.size": 2.0,
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "legend.frameon": False,
        "legend.fontsize": BASE_FONT_PT,
        "savefig.dpi": DPI,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }


def check() -> None:
    """Assert the parts of the standard a machine can check. Raises AssertionError."""
    rules = rc()
    assert rules["axes.spines.top"] and rules["axes.spines.right"], "full box required"
    assert not rules["xtick.top"] and not rules["ytick.right"], "no ticks on the top/right frame"
    assert rules["axes.edgecolor"] == BLACK and rules["xtick.color"] == BLACK
    assert rules["axes.labelweight"] == "bold"
    assert len(SERIES) == len(set(SERIES)) and len(SERIES) == 8
    assert MIN_PRINTED_PT >= 1.2 / 25.4 * 72, "printed lettering must reach 1.2 mm"
    # Nature figure production spec: 89/183 mm and 5-7 pt figure text.
    assert COLUMN_MM == 89.0 and PAGE_MM == 183.0, "figure widths follow the Nature spec"
    assert 5.0 <= BASE_FONT_PT <= 7.0 and 5.0 <= LABEL_FONT_PT <= 7.0, "figure text stays in the 5-7 pt band"
    assert rules["font.family"] == "sans-serif", "Nature asks for a consistent sans-serif"


def pt_to_mm(points: float) -> float:
    return points / 72 * 25.4
