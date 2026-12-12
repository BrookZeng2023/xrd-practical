"""Bragg geometry for cubic crystals. Pure functions, angles in degrees."""

import math

CU_KA1 = 1.54056  # Å
CU_KA2 = 1.54439  # Å


def d_cubic(a: float, hkl: tuple[int, int, int]) -> float:
    """Plane spacing of a cubic lattice: d = a / sqrt(h² + k² + l²)."""
    s = sum(i * i for i in hkl)
    if s == 0:
        raise ValueError("hkl must not be (0, 0, 0)")
    return a / math.sqrt(s)


def two_theta(d: float, wavelength: float = CU_KA1) -> float:
    """Bragg angle 2θ for spacing d; raises if the reflection is not reachable."""
    s = wavelength / (2 * d)
    if not 0 < s <= 1:
        raise ValueError(f"no Bragg reflection for d={d:.4f} Å at λ={wavelength} Å")
    return 2 * math.degrees(math.asin(s))


def d_from_two_theta(tth: float, wavelength: float = CU_KA1) -> float:
    return wavelength / (2 * math.sin(math.radians(tth / 2)))


def lattice_parameter(tth: float, hkl: tuple[int, int, int], wavelength: float = CU_KA1) -> float:
    """Cubic a from one measured reflection."""
    return d_from_two_theta(tth, wavelength) * math.sqrt(sum(i * i for i in hkl))


def lattice_parameter_range(
    tth: float, half_width: float, hkl: tuple[int, int, int], wavelength: float = CU_KA1
) -> tuple[float, float]:
    """a and its error when 2θ is known to ±half_width (the practical uses FWHM as the range)."""
    a = lattice_parameter(tth, hkl, wavelength)
    lo = lattice_parameter(tth + half_width, hkl, wavelength)
    hi = lattice_parameter(tth - half_width, hkl, wavelength)
    return a, (hi - lo) / 2


def offset_angle(surface: tuple[int, int, int], plane: tuple[int, int, int]) -> float:
    """Angle between two cubic plane normals, e.g. (001):(204) = 26.57°."""
    dot = sum(a * b for a, b in zip(surface, plane, strict=True))
    norm = math.sqrt(sum(a * a for a in surface)) * math.sqrt(sum(b * b for b in plane))
    return math.degrees(math.acos(max(-1.0, min(1.0, dot / norm))))


def ka2_position(tth_ka1: float) -> float | None:
    """Where the Cu Kα2 companion of a Kα1 line appears; None if unreachable."""
    try:
        return two_theta(d_from_two_theta(tth_ka1, CU_KA1), CU_KA2)
    except ValueError:
        return None


def doublet_window(tth: float, fwhm: float) -> tuple[float, float]:
    """Cu Kα integration bounds with a 1.5 FWHM margin on either side of the pair."""
    return tth - 1.5 * fwhm, (ka2_position(tth) or tth) + 1.5 * fwhm
