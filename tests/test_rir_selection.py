"""Line selection must distinguish resolved neighbours from a shared maximum."""

from pathlib import Path

import numpy as np
import pytest

from xrd_practical.adapters.report_out.tables import write_markdown
from xrd_practical.application.powder import analyze_powder
from xrd_practical.domain.identify import scaled_intensity, select_rir_line
from xrd_practical.domain.models import Pattern, Peak, ReferencePhase

WINDOW = (20.0, 60.0)
A = ReferencePhase("A", "A", (30.0, 42.0), (100.0, 50.0), ("200", "220"), 2.0)
B = ReferencePhase("B", "B", (30.8,), (100.0,), ("200",), 1.0)


def test_resolved_pair_inside_one_degree() -> None:
    peaks = [Peak(30.02, 200, 0.12), Peak(30.82, 100, 0.14), Peak(42, 40, 0.15)]
    line = select_rir_line(peaks, A, [B], WINDOW)
    assert line and line.hkl == "200" and line.observed == peaks[0]
    assert line.scaled_intensity == pytest.approx(24)
    assert scaled_intensity(peaks, A, [B], WINDOW, clearance=1.0) == pytest.approx(12)


@pytest.mark.parametrize("width", [None, 0.0, 0.5])
def test_uncertain_or_broad_neighbour_selects_secondary_line(width: float | None) -> None:
    peaks = [Peak(30, 200, 0.12), Peak(30.8, 100, width), Peak(42, 40, 0.15)]
    line = select_rir_line(peaks, A, [B], WINDOW)
    assert line and line.hkl == "220"
    assert line.scaled_intensity == pytest.approx(12)


def test_measured_spacing_can_veto_reference_spacing() -> None:
    peaks = [Peak(30.15, 200, 0.2), Peak(30.65, 100, 0.2)]
    assert select_rir_line(peaks, A, [B], WINDOW) is None


def test_shared_maximum_withholds_entire_mixture(tmp_path: Path) -> None:
    class Finder:
        def find(self, pattern: Pattern) -> list[Peak]:
            return [Peak(30.06, 100, 0.02), Peak(42, 40, 0.15)]

    other = ReferencePhase("C", "C", (30.12,), (100.0,), ("200",), 1.0)
    pattern = Pattern("mix", np.linspace(20, 60, 3), np.zeros(3))
    result = analyze_powder(pattern, Finder(), [A, other])
    assert len(result.matches) == 2 and not result.rir
    assert result.notes == ["RIR unavailable: no isolated line for C"]
    path = tmp_path / "summary.md"
    write_markdown([], [result], path)
    assert path.read_text().count("N/A") == 2


def test_doublet_integration_includes_companion_but_not_next_peak() -> None:
    from xrd_practical.adapters.peaks import _integrate
    from xrd_practical.domain.bragg import ka2_position

    x = np.linspace(40, 50, 10001)
    t = 45.0
    companion = ka2_position(t)
    assert companion is not None
    y = np.zeros_like(x)
    for centre, area in [(t, 2), (companion, 1), (46.0, 10)]:
        y += area * np.exp(-0.5 * ((x - centre) / 0.02) ** 2) / (0.02 * np.sqrt(2 * np.pi))
    area = _integrate(x, y, t, 0.05)
    assert area == pytest.approx(3, rel=0.001)
    assert _integrate(x, y, 40.02, 0.05) is None


def test_integrated_area_and_legacy_proxy_are_distinct() -> None:
    peaks = [Peak(30, 100, 0.12, 18.5)]
    assert scaled_intensity(peaks, A, [], WINDOW) == 18.5
    assert scaled_intensity(peaks, A, [], WINDOW, clearance=1.0) == 12
    assert scaled_intensity(peaks, A, [], (29.95, 60)) == 0
