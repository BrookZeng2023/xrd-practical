"""Composition root: build concrete adapters for the use cases."""

from importlib.resources import files
from pathlib import Path

from xrd_practical.adapters.pattern_io import TextPatternReader
from xrd_practical.adapters.peakfit import LmfitScanFitter
from xrd_practical.adapters.peaks import ScipyPeakFinder
from xrd_practical.adapters.reference import CifLibrary
from xrd_practical.adapters.report_out import FileResultWriter
from xrd_practical.adapters.rietveld import GsasRefiner, load_gsas
from xrd_practical.application.run_all import Toolkit

DATA = Path(str(files("xrd_practical") / "data"))
DEFAULT_REFS = DATA / "refs"
DEFAULT_INSTPRM = DATA / "cu_ka_lab.instprm"


def build_toolkit(refs: Path | None, instprm: Path | None, rietveld: bool) -> Toolkit:
    refs = refs or DEFAULT_REFS
    refiner = None
    if rietveld:
        load_gsas()  # fail fast with install instructions
        refiner = GsasRefiner(refs, instprm or DEFAULT_INSTPRM)
    return Toolkit(
        reader=TextPatternReader(),
        fitter=LmfitScanFitter(),
        finder=ScipyPeakFinder(),
        library=CifLibrary(refs),
        writer=FileResultWriter(),
        refiner=refiner,
    )
