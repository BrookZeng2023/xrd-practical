"""File-system ResultWriter: figures/, CSV, JSON and a Markdown summary under one output folder."""

from collections.abc import Sequence
from pathlib import Path

from xrd_practical.adapters.report_out.plots import plot_powder, plot_scan
from xrd_practical.adapters.report_out.tables import write_json, write_markdown, write_phases_csv, write_scans_csv
from xrd_practical.domain.models import Pattern, PowderResult, ReferencePhase, ScanFit


class FileResultWriter:
    def write_scan(self, fit: ScanFit, pattern: Pattern, out: Path) -> None:
        (out / "figures").mkdir(parents=True, exist_ok=True)
        plot_scan(fit, pattern, out / "figures" / f"{pattern.name}.png")

    def write_powder(self, result: PowderResult, pattern: Pattern, refs: Sequence[ReferencePhase], out: Path) -> None:
        (out / "figures").mkdir(parents=True, exist_ok=True)
        plot_powder(result, pattern, refs, out / "figures" / f"{pattern.name}.png")

    def write_summary(self, scans: Sequence[ScanFit], powders: Sequence[PowderResult], out: Path) -> None:
        write_json(scans, powders, out / "results.json")
        write_scans_csv(scans, out / "scans.csv")
        write_phases_csv(powders, out / "phases.csv")
        write_markdown(scans, powders, out / "summary.md")
