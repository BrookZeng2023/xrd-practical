"""Read two-column 2θ/counts text files (.xy, .xye, .csv, .txt, .dat)."""

from pathlib import Path

import numpy as np

from xrd_practical.domain.models import Pattern

TEXT_SUFFIXES = {".xy", ".xye", ".csv", ".txt", ".dat"}


class TextPatternReader:
    def read(self, path: Path) -> Pattern:
        if path.suffix.lower() not in TEXT_SUFFIXES:
            raise ValueError(f"{path.name}: unsupported format {path.suffix!r}; export as .xy or .csv")
        rows = []
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.replace(",", " ").replace(";", " ").split()
            try:
                rows.append((float(parts[0]), float(parts[1])))
            except (IndexError, ValueError):
                continue  # header or comment line
        if len(rows) < 3:
            raise ValueError(f"{path.name}: fewer than 3 numeric (2θ, counts) rows")
        data = np.array(sorted(rows))
        return Pattern(name=path.stem, two_theta=data[:, 0], counts=data[:, 1])
