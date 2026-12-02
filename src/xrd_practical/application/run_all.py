"""One command: every measurement file in, every result out."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from xrd_practical.application.ports import (
    PatternReader,
    PeakFinder,
    ReferenceLibrary,
    Refiner,
    ResultWriter,
    ScanFitter,
)
from xrd_practical.application.powder import analyze_powder
from xrd_practical.application.scan import analyze_scan
from xrd_practical.domain.models import PowderResult, ScanFit
from xrd_practical.domain.naming import is_peak_scan


@dataclass
class Toolkit:
    reader: PatternReader
    fitter: ScanFitter
    finder: PeakFinder
    library: ReferenceLibrary
    writer: ResultWriter
    refiner: Refiner | None = None


@dataclass
class RunReport:
    scans: list[ScanFit] = field(default_factory=list)
    powders: list[PowderResult] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


def run_all(files: Sequence[Path], out: Path, kit: Toolkit) -> RunReport:
    """Peak scans (< 10° span) get a profile fit; wider patterns get phase ID, RIR and Rietveld."""
    if not files:
        raise ValueError("no measurement files given")
    out.mkdir(parents=True, exist_ok=True)
    refs = list(kit.library.phases())
    report = RunReport()
    for path in files:
        try:
            pattern = kit.reader.read(path)
            span = float(pattern.two_theta.max() - pattern.two_theta.min())
            if is_peak_scan(span):
                fit = analyze_scan(pattern, kit.fitter)
                kit.writer.write_scan(fit, pattern, out)
                report.scans.append(fit)
            else:
                res = analyze_powder(pattern, kit.finder, refs, kit.refiner, out / "rietveld" / pattern.name)
                kit.writer.write_powder(res, pattern, refs, out)
                report.powders.append(res)
                report.problems += [f"{res.name}: {n}" for n in res.notes if n.startswith("Rietveld failed")]
        except (ValueError, RuntimeError, OSError) as exc:
            report.problems.append(f"{path.name}: {exc}")
    kit.writer.write_summary(report.scans, report.powders, out)
    return report
