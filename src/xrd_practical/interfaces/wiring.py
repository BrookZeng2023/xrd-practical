"""Composition root: build concrete adapters for the use cases."""

from importlib.resources import files
from pathlib import Path

from xrd_practical.adapters.gsas_env import GsasUnavailable, load_gsas
from xrd_practical.adapters.gsas_reader import GsasPatternReader
from xrd_practical.adapters.pattern_io import AutoPatternReader
from xrd_practical.adapters.peakfit import LmfitScanFitter
from xrd_practical.adapters.peaks import ScipyPeakFinder
from xrd_practical.adapters.reference import CifLibrary
from xrd_practical.adapters.report_out import FileResultWriter
from xrd_practical.adapters.rietveld import GsasRefiner
from xrd_practical.application.run_all import Toolkit

DATA = Path(str(files("xrd_practical") / "data"))
DEFAULT_REFS = DATA / "refs"
DEFAULT_INSTPRM = DATA / "cu_ka_lab.instprm"


def gsas_ready() -> bool:
    try:
        load_gsas()
    except GsasUnavailable:
        return False
    return True


def build_toolkit(refs: Path | None, instprm: Path | None, rietveld: bool) -> Toolkit:
    refs = refs or DEFAULT_REFS
    has_gsas = gsas_ready()
    if rietveld and not has_gsas:
        load_gsas()  # raises with install instructions
    return Toolkit(
        reader=AutoPatternReader(GsasPatternReader() if has_gsas else None),
        fitter=LmfitScanFitter(),
        finder=ScipyPeakFinder(),
        library=CifLibrary(refs),
        writer=FileResultWriter(),
        refiner=GsasRefiner(refs, instprm or DEFAULT_INSTPRM) if rietveld else None,
    )
