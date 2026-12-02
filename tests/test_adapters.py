from pathlib import Path

import pytest

from xrd_practical.adapters.pattern_io import TextPatternReader
from xrd_practical.adapters.peakfit import LmfitScanFitter
from xrd_practical.adapters.qualx import parse_cards
from xrd_practical.adapters.reference import CifLibrary
from xrd_practical.adapters.synthetic import simulate_scan


def test_reader_skips_headers_and_sorts(tmp_path: Path) -> None:
    f = tmp_path / "s.csv"
    f.write_text("2theta,counts\n# comment\n12,5\n10,3\n11,4\n")
    p = TextPatternReader().read(f)
    assert p.two_theta.tolist() == [10, 11, 12] and p.counts.tolist() == [3, 4, 5]


@pytest.mark.parametrize("content,suffix", [("a b\n", ".xy"), ("1 2\n", ".raw")])
def test_reader_rejects_bad_files(tmp_path: Path, content: str, suffix: str) -> None:
    f = tmp_path / f"s{suffix}"
    f.write_text(content)
    with pytest.raises(ValueError):
        TextPatternReader().read(f)


def test_reference_lines_and_rir(library: CifLibrary) -> None:
    phases = {p.name: p for p in library.phases()}
    assert set(phases) == {"LiF", "NaCl", "KCl", "RbCl"}
    nacl = phases["NaCl"]
    strongest = nacl.two_theta[nacl.intensity.index(max(nacl.intensity))]
    assert strongest == pytest.approx(31.70, abs=0.02)
    assert all(p.rir > 0 for p in phases.values())


def test_library_requires_corundum(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        CifLibrary(tmp_path)


def test_eleven_point_scan_recovers_centre() -> None:
    centre, _, fwhm, _ = LmfitScanFitter().fit(simulate_scan(44.95, fwhm=0.6))
    assert centre == pytest.approx(44.95, abs=0.05)
    assert fwhm == pytest.approx(0.6, rel=0.15)


def test_qualx_card_parsing() -> None:
    out = "noise\n  [1010990] Lithium fluoride    | F Li   | F m -3 m\nFound 1 card(s):\n"
    (card,) = parse_cards(out)
    assert (card.card_id, card.formula, card.space_group) == ("1010990", "F Li", "F m -3 m")


@pytest.mark.parametrize(
    ("stem", "text"),
    [("LiF_002", "LiF (002)"), ("mix_LiF30_NaCl70", "mix LiF$_{30}$ NaCl$_{70}$"), ("Al2O3", "Al$_{2}$O$_{3}$")],
)
def test_figure_text_has_no_underscores(stem: str, text: str) -> None:
    from xrd_practical.adapters.report_out.plots import display_name

    assert display_name(stem) == text
