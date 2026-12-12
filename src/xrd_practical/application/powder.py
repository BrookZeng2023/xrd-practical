"""Practical part 2: powder patterns -> phases, RIR semi-quant, optional Rietveld."""

from collections.abc import Sequence
from pathlib import Path

from xrd_practical.application.ports import PeakFinder, Refiner
from xrd_practical.domain.identify import identify, select_rir_line, unexplained
from xrd_practical.domain.models import Pattern, PowderResult, Quantity, ReferencePhase
from xrd_practical.domain.quant import rir_weight_percent


def analyze_powder(
    pattern: Pattern,
    finder: PeakFinder,
    refs: Sequence[ReferencePhase],
    refiner: Refiner | None = None,
    workdir: Path | None = None,
) -> PowderResult:
    peaks = finder.find(pattern)
    window = (float(pattern.two_theta.min()), float(pattern.two_theta.max()))
    matches = identify(peaks, refs, window)
    result = PowderResult(name=pattern.name, peaks=peaks, matches=matches, rir=[])
    if not matches:
        result.notes.append("no reference phase matched; check refs/ or run a QualX3 database search")
        return result
    found = [r for r in refs if r.name in {m.name for m in matches}]
    extra = unexplained(peaks, found)
    if extra:
        result.notes.append("unexplained peaks at 2θ = " + ", ".join(f"{p.two_theta:.2f}" for p in extra))
    blocked = []
    for ref in found:
        line = select_rir_line(peaks, ref, [r for r in found if r is not ref], window)
        if line is None:
            blocked.append(ref.name)
        else:
            result.rir_lines.append(line)
    if blocked:
        result.notes.append(f"RIR unavailable: no isolated line for {', '.join(blocked)}")
    else:
        intensity = {line.phase: line.scaled_intensity for line in result.rir_lines}
        wt = rir_weight_percent(intensity, {r.name: r.rir for r in found})
        result.rir = [Quantity(phase=k, weight_percent=v) for k, v in wt.items()]
    if refiner is not None and workdir is not None:
        try:
            result.rietveld, result.rietveld_wr, result.rietveld_gof = refiner.refine(
                pattern, [m.name for m in matches], workdir
            )
        except Exception as exc:  # report and keep the other results
            result.notes.append(f"Rietveld failed: {exc}")
    return result
