"""End-to-end benchmark on synthetic data with known composition."""

from pathlib import Path

import pytest

from xrd_practical.adapters import gsas_env
from xrd_practical.adapters.synthetic import simulate_powder, simulate_scan, write_xrdml, write_xy
from xrd_practical.interfaces.cli import main
from xrd_practical.interfaces.wiring import DEFAULT_REFS, gsas_ready

needs_gsas = pytest.mark.skipif(not gsas_ready(), reason="GSAS-II not installed (run `xrdp setup`)")


@pytest.fixture
def no_gsas(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def boom() -> None:
        raise ImportError("GSASII")

    monkeypatch.setattr(gsas_env, "_import", boom)
    monkeypatch.setenv("XRDP_HOME", str(tmp_path / "empty-home"))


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
    assert {line.phase for line in powder.rir_lines} == set(rir)
    for line in powder.rir_lines:
        assert line.relative_intensity == pytest.approx(100)
        assert line.observed.doublet_area == pytest.approx(line.scaled_intensity)
    assert not any(n.startswith("unexplained") for n in powder.notes)
    for name in ("summary.md", "results.json", "scans.csv", "phases.csv", "figures/mix.png"):
        assert (tmp_path / name).exists()


@pytest.mark.gsas
@needs_gsas
def test_rietveld_recovers_weight_fractions(data: Path, tmp_path: Path) -> None:
    from xrd_practical.adapters.pattern_io import TextPatternReader
    from xrd_practical.adapters.rietveld import GsasRefiner

    pattern = TextPatternReader().read(data / "mix.xy")
    q, wr, gof = GsasRefiner(DEFAULT_REFS, DEFAULT_REFS.parent / "cu_ka_lab.instprm").refine(
        pattern, ["LiF", "NaCl"], tmp_path
    )
    wt = {x.phase: x.weight_percent for x in q}
    assert wt["LiF"] == pytest.approx(30, abs=3)
    assert wt["NaCl"] == pytest.approx(70, abs=3)
    assert wr < 25 and gof is not None


def test_cli_missing_input_exits_nonzero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["run", str(tmp_path / "nope"), "--no-rietveld", "--out", str(tmp_path)]) == 2
    assert "no such file" in capsys.readouterr().err


@pytest.mark.usefixtures("no_gsas")
def test_run_without_gsas_skips_rietveld(data: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["run", str(data), "--out", str(tmp_path / "o")]) == 0
    assert "Rietveld skipped" in capsys.readouterr().err
    assert (tmp_path / "o" / "summary.md").exists()


@pytest.mark.usefixtures("no_gsas")
def test_instrument_file_without_gsas_points_to_setup(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write_xrdml(simulate_powder({DEFAULT_REFS / "NaCl.cif": 1.0}), tmp_path / "s.xrdml")
    assert main(["run", str(tmp_path / "s.xrdml"), "--out", str(tmp_path / "o")]) == 1
    assert "xrdp setup" in capsys.readouterr().err


@pytest.mark.gsas
@needs_gsas
def test_gsas_reader_matches_text_reader(tmp_path: Path) -> None:
    from xrd_practical.adapters.gsas_reader import GsasPatternReader
    from xrd_practical.adapters.pattern_io import TextPatternReader

    mix = simulate_powder({DEFAULT_REFS / "NaCl.cif": 1.0})
    write_xy(mix, tmp_path / "s.xy")
    write_xrdml(mix, tmp_path / "s.xrdml")
    a, b = TextPatternReader().read(tmp_path / "s.xy"), GsasPatternReader().read(tmp_path / "s.xrdml")
    assert b.two_theta == pytest.approx(a.two_theta, abs=1e-3)
    assert b.counts == pytest.approx(a.counts, rel=1e-3, abs=1)


def test_cli_bad_file_is_reported(tmp_path: Path) -> None:
    (tmp_path / "broken.xy").write_text("not data\n")
    assert main(["run", str(tmp_path / "broken.xy"), "--no-rietveld", "--out", str(tmp_path / "o")]) == 1


def test_cli_predict(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["predict", "4.03", "204", "--surface", "001"]) == 0
    out = capsys.readouterr().out
    assert "117.47" in out and "26.57" in out
