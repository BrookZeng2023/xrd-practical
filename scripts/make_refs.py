"""Regenerate refs/*.cif from textbook structures (room-temperature lattice constants).

Rock-salt halides: Fm-3m, cation at 4a (0,0,0), anion at 4b (1/2,1/2,1/2).
Corundum: R-3c (hexagonal setting), Al 12c (0,0,z), O 18e (x,0,1/4).
Lattice constants: ICDD/NIST reference values; corundum from NIST SRM 676a.
"""

from pathlib import Path

from pymatgen.core import Lattice, Structure
from pymatgen.io.cif import CifWriter

ROCKSALT = {
    "LiF": ("Li", "F", 4.0263),
    "NaCl": ("Na", "Cl", 5.6402),
    "KCl": ("K", "Cl", 6.2917),
    "RbCl": ("Rb", "Cl", 6.5810),
}


def rocksalt(cation: str, anion: str, a: float) -> Structure:
    return Structure.from_spacegroup("Fm-3m", Lattice.cubic(a), [cation, anion], [[0, 0, 0], [0.5, 0.5, 0.5]])


def corundum() -> Structure:
    lattice = Lattice.hexagonal(4.75916, 12.9926)
    return Structure.from_spacegroup("R-3c", lattice, ["Al", "O"], [[0, 0, 0.35216], [0.30624, 0, 0.25]])


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "src/xrd_practical/data/refs"
    out.mkdir(exist_ok=True)
    for name, (cation, anion, a) in ROCKSALT.items():
        CifWriter(rocksalt(cation, anion, a), symprec=0.01).write_file(out / f"{name}.cif")
    CifWriter(corundum(), symprec=0.01).write_file(out / "corundum.cif")


if __name__ == "__main__":
    main()
