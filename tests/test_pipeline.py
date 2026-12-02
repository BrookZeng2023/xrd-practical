"""End-to-end benchmark on synthetic data with known composition."""

from pathlib import Path

import pytest

from xrd_practical.adapters.synthetic import simulate_powder, simulate_scan, write_xy
from xrd_practical.interfaces.cli import main
from xrd_practical.interfaces.wiring import DEFAULT_REFS


def _gsas_available() -> bool:
    try:
        import GSASII.GSASIIscriptable  # noqa: F401
    except ImportError:
        return False
    return True


@pytest.fixture(scope="module")
def data(tmp_path_factory: pytest.TempPathFactory) -> Path:
    d = tmp_path_factory.mktemp("data")
    write_xy(simulate_powder({DEFAULT_REFS / "LiF.cif": 0.3, DEFAULT_REFS / "NaCl.cif": 0.7}), d / "mix.xy")
    write_xy(simulate_scan(31.70), d / "NaCl_002.xy")
    return d


def test_run_without_rietveld(data: Path, tmp_path: Path) -> None:
    from xrd_practical.application.run_all import run_all
    from xrd_practical.interfaces.wiring import build_toolkit

    report = run_all(sorted(data.iterdir()), tmp_path, build_toolkit(None, None, rietveld=False))
    assert not report.problems
    (scan,) = report.scans
    assert scan.a == pytest.approx(5.64, abs=0.01)
    (powder,) = report.powders
    assert {m.name for m in powder.matches} == {"LiF", "NaCl"}
    rir = {q.phase: q.weight_percent for q in powder.rir}
    assert rir["LiF"] == pytest.approx(30, rel=0.10)
    assert not any(n.startswith("unexplained") for n in powder.notes)
    for name in ("summary.md", "results.json", "scans.csv", "phases.csv", "figures/mix.png"):
        assert (tmp_path / name).exists()


@pytest.mark.gsas
@pytest.mark.skipif(not _gsas_available(), reason="GSAS-II not installed")
def test_rietveld_recovers_weight_fractions(data: Path, tmp_path: Path) -> None:
    from xrd_practical.adapters.pattern_io import TextPatternReader
    from xrd_practical.adapters.rietveld import GsasRefiner

    pattern = TextPatternReader().read(data / "mix.xy")
    q, wr = GsasRefiner(DEFAULT_REFS, DEFAULT_REFS.parent / "cu_ka_lab.instprm").refine(
        pattern, ["LiF", "NaCl"], tmp_path
    )
    wt = {x.phase: x.weight_percent for x in q}
    assert wt["LiF"] == pytest.approx(30, abs=3)
    assert wt["NaCl"] == pytest.approx(70, abs=3)
    assert wr < 25


def test_cli_missing_input_exits_nonzero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["run", str(tmp_path / "nope"), "--no-rietveld", "--out", str(tmp_path)]) == 2
    assert "no such file" in capsys.readouterr().err


def test_cli_without_gsas_explains_install(
    monkeypatch: pytest.MonkeyPatch, data: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    import xrd_practical.adapters.rietveld as rv

    def boom(name: str) -> None:
        raise ImportError(name)

    monkeypatch.setattr(rv.importlib, "import_module", boom)
    assert main(["run", str(data), "--out", str(tmp_path)]) == 2
    assert "GSAS-II is not installed" in capsys.readouterr().err


def test_cli_bad_file_is_reported(tmp_path: Path) -> None:
    (tmp_path / "broken.xy").write_text("not data\n")
    assert main(["run", str(tmp_path / "broken.xy"), "--no-rietveld", "--out", str(tmp_path / "o")]) == 1


def test_cli_predict(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["predict", "4.03", "204", "--surface", "001"]) == 0
    out = capsys.readouterr().out
    assert "117.47" in out and "26.57" in out
