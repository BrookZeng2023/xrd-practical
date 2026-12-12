"""Machine-readable (JSON, CSV) and human-readable (Markdown) result files."""

import csv
import json
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from xrd_practical.domain.models import PowderResult, ScanFit


def _powder_dict(r: PowderResult) -> dict:
    d = asdict(r)
    d["peaks"] = [{k: round(v, 4) if isinstance(v, float) else v for k, v in p.items()} for p in d["peaks"]]
    return d


def write_json(scans: Sequence[ScanFit], powders: Sequence[PowderResult], path: Path) -> None:
    data = {"scans": [asdict(s) for s in scans], "powders": [_powder_dict(p) for p in powders]}
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def write_scans_csv(scans: Sequence[ScanFit], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            ["file", "hkl", "two_theta_deg", "two_theta_err_deg", "fwhm_deg", "height", "a_angstrom", "a_err_angstrom"]
        )
        for s in scans:
            hkl = "".join(map(str, s.hkl)) if s.hkl else ""
            w.writerow(
                [
                    s.name,
                    hkl,
                    f"{s.center:.4f}",
                    f"{s.center_err:.4f}",
                    f"{s.fwhm:.4f}",
                    f"{s.height:.0f}",
                    "" if s.a is None else f"{s.a:.4f}",
                    "" if s.a_err is None else f"{s.a_err:.4f}",
                ]
            )


def write_phases_csv(powders: Sequence[PowderResult], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            ["file", "phase", "match_score", "rir_wt_percent", "rietveld_wt_percent", "rietveld_sigma", "rietveld_wR"]
        )
        for p in powders:
            rir = {q.phase: q for q in p.rir}
            rv = {q.phase: q for q in p.rietveld}
            for m in p.matches:
                q = rv.get(m.name)
                w.writerow(
                    [
                        p.name,
                        m.name,
                        f"{m.score:.2f}",
                        f"{rir[m.name].weight_percent:.1f}" if m.name in rir else "",
                        "" if q is None else f"{q.weight_percent:.1f}",
                        "" if q is None or q.sigma is None else f"{q.sigma:.1f}",
                        "" if p.rietveld_wr is None else f"{p.rietveld_wr:.2f}",
                    ]
                )


def write_markdown(scans: Sequence[ScanFit], powders: Sequence[PowderResult], path: Path) -> None:
    lines = ["# XRD analysis summary", ""]
    if scans:
        lines += ["## Peak scans", "", "| file | hkl | 2θ (°) | FWHM (°) | a (Å) |", "|---|---|---|---|---|"]
        for s in scans:
            a = "" if s.a is None or s.a_err is None else f"{s.a:.4f} ± {s.a_err:.4f}"
            hkl = "".join(map(str, s.hkl)) if s.hkl else ""
            lines.append(f"| {s.name} | {hkl} | {s.center:.3f} | {s.fwhm:.3f} | {a} |")
        lines.append("")
    for p in powders:
        lines += [f"## {p.name}", "", "| phase | score | RIR wt% | Rietveld wt% |", "|---|---|---|---|"]
        rir = {q.phase: q.weight_percent for q in p.rir}
        rv = {q.phase: q for q in p.rietveld}
        for m in p.matches:
            q = rv.get(m.name)
            rvs = "" if q is None else f"{q.weight_percent:.1f}" + ("" if q.sigma is None else f" ± {q.sigma:.1f}")
            estimate = f"{rir[m.name]:.1f}" if m.name in rir else "N/A"
            lines.append(f"| {m.name} | {m.score:.2f} | {estimate} | {rvs} |")
        if p.rir:
            lines += ["", "RIR inputs (calculated references, width-based selection):", ""]
            for line in p.rir_lines:
                lines.append(
                    f"- {line.phase} ({line.hkl}) at {line.observed.two_theta:.3f}°, "
                    f"relative intensity {line.relative_intensity:.2f}%, "
                    f"scaled intensity {line.scaled_intensity:.3f}, I/Ic {line.rir:.4f}"
                )
        if p.rietveld_wr is not None:
            gof = "" if p.rietveld_gof is None else f", GOF = {p.rietveld_gof:.2f}"
            lines.append(f"\nRietveld wR = {p.rietveld_wr:.2f} %{gof}")
        lines += [f"\n> {n}" for n in p.notes] + [""]
    path.write_text("\n".join(lines), encoding="utf-8")
