"""Practical part 1: single-crystal peak scans -> peak position, width and lattice parameter."""

from xrd_practical.application.ports import ScanFitter
from xrd_practical.domain.bragg import CU_KA1, lattice_parameter_range
from xrd_practical.domain.models import Pattern, ScanFit
from xrd_practical.domain.naming import parse_hkl


def analyze_scan(pattern: Pattern, fitter: ScanFitter, wavelength: float = CU_KA1) -> ScanFit:
    """Fit the peak; if the file name carries hkl, convert 2θ ± FWHM/2 into a ± error on a."""
    center, err, fwhm, height = fitter.fit(pattern)
    hkl = parse_hkl(pattern.name)
    a = a_err = None
    if hkl is not None and any(hkl):
        a, a_err = lattice_parameter_range(center, fwhm / 2, hkl, wavelength)
    return ScanFit(pattern.name, hkl, center, err, fwhm, height, a, a_err)
