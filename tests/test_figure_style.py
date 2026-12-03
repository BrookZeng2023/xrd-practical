"""The figure standard (docs/figure-style.md) as checks: sizes, frame, ticks, legibility."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from xrd_practical.adapters.report_out import style
from xrd_practical.adapters.report_out.plots import (
    POWDER_RANGE,
    _flush_x,
    display_name,
    formula_text,
    plot_powder,
    plot_rietveld,
    plot_scan,
    rietveld_caption,
)
from xrd_practical.domain.models import Pattern, PowderResult, ReferencePhase, ScanFit
from xrd_practical.interfaces.wiring import DEFAULT_REFS


def test_style_invariants() -> None:
    style.check()  # raises AssertionError if the standard is broken


def test_lettering_stays_legible_at_column_width() -> None:
    assert style.pt_to_mm(style.MIN_PRINTED_PT) >= 1.2
    assert style.pt_to_mm(style.MARKER_PT) >= 1.0


def test_all_series_colours_distinct_and_from_palette() -> None:
    assert len(style.SERIES) == 8 == len(set(style.SERIES))
    assert all(c.startswith("#") and len(c) == 7 for c in style.SERIES)


def _pattern(x: np.ndarray, y: np.ndarray, name: str = "mix_LiF30_NaCl70") -> Pattern:
    return Pattern(name=name, two_theta=x, counts=y)


def test_x_axis_is_flush() -> None:
    x = np.linspace(15, 95, 3)
    with plt.rc_context(style.rc()):
        _, ax = plt.subplots()
        _flush_x(ax, x)
        assert ax.get_xlim() == (20.0, 90.0)  # powder range, no side margin
        _flush_x(ax, np.linspace(43, 47, 3), window=None)
        assert ax.get_xlim() == (43.0, 47.0)  # single scan: the data itself


def test_powder_figure_renders(tmp_path: Path) -> None:
    x = np.linspace(20, 90, 500)
    y = 100 + 500 * np.exp(-(((x - 45) / 0.2) ** 2))
    ref = ReferencePhase(
        name="LiF", formula="LiF", two_theta=(44.9, 65.4), intensity=(100.0, 40.0), hkl=("002", "022"), rir=2.0
    )
    result = PowderResult(name="mix_LiF30_NaCl70", peaks=[], matches=[], rir=[])
    out = tmp_path / "p.png"
    plot_powder(result, _pattern(x, y), [ref], out)
    assert out.stat().st_size > 10_000


def test_scan_figure_uses_column_width(tmp_path: Path) -> None:
    x = np.linspace(42, 48, 200)
    y = 200 + 4000 * np.exp(-0.5 * ((x - 44.95) / 0.25) ** 2)
    fit = ScanFit(
        name="LiF_002", hkl=(0, 0, 2), center=44.95, center_err=0.002, fwhm=0.6, height=4000.0, a=4.03, a_err=0.03
    )
    out = tmp_path / "s.png"
    plot_scan(fit, _pattern(x, y, "LiF_002"), out)
    width_px = plt.imread(out).shape[1]
    assert width_px >= int(style.DPI * style.COLUMN_MM / 25.4 * 0.8)  # rendered at the column size


def test_rietveld_figure_and_caption(tmp_path: Path) -> None:
    x = np.linspace(20, 90, 800)
    yobs = 100 + 1000 * np.exp(-(((x - 31) / 0.15) ** 2))
    ycalc = yobs * 0.98
    out = tmp_path / "r.png"
    plot_rietveld(x, yobs, ycalc, {"LiF": (31.0,), "NaCl": (27.0,)}, "mix_LiF30_NaCl70", 17.5, out, gof=1.37)
    assert out.stat().st_size > 10_000
    caption = rietveld_caption("mix_LiF30_NaCl70", 17.5, 1.37)
    assert "$R_\\mathrm{wp}$ = 17.50%" in caption and "GOF = 1.37" in caption


def test_text_helpers() -> None:
    assert display_name("LiF_002") == "LiF (002)"
    assert display_name("mix_LiF30_NaCl70") == "mix LiF$_{30}$ NaCl$_{70}$"
    assert formula_text("Al2O3") == "Al$_{2}$O$_{3}$"
    assert formula_text("Ca(OH)2") == "Ca(OH)$_{2}$"


def test_powder_window_is_20_to_90() -> None:
    assert POWDER_RANGE == (20.0, 90.0)
    assert DEFAULT_REFS.is_dir()


def _paper_format_profile() -> dict:
    """The brook-format standard that owns figure geometry; skip when it is not on this machine."""
    import json
    import os

    directory = os.environ.get("BROOK_FORMAT_STANDARDS") or str(
        Path.home() / "Brook/Repos/brook-infra/components/brook-format/standards"
    )
    path = Path(directory) / "sfpc-base.json"
    if not path.is_file():
        import pytest

        pytest.skip("brook-format standards not available")
    profile, seen = json.loads(path.read_text(encoding="utf-8")), set()
    while "extends" in profile:
        parent = profile.pop("extends")
        assert parent not in seen
        seen.add(parent)
        with (Path(directory) / f"{parent}.json").open(encoding="utf-8") as fh:
            profile = {**json.load(fh), **profile}
    return profile


def test_geometry_matches_the_paper_format_profile() -> None:
    spec = _paper_format_profile()["figure"]["production"]
    assert style.COLUMN_MM == spec["width_single_mm"]
    assert style.PAGE_MM == spec["width_double_mm"]
    assert spec["text_pt_min"] <= style.BASE_FONT_PT <= spec["text_pt_max"]
    assert spec["text_pt_min"] <= style.LABEL_FONT_PT <= spec["text_pt_max"]
    assert style.MIN_PRINTED_PT == spec["text_pt_min"]
    assert style.DPI <= spec["dpi_max"]
