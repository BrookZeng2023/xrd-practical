"""Read patterns: two-column text directly, anything else through an injected fallback (GSAS-II importers)."""

from pathlib import Path
from typing import Protocol

import numpy as np

from xrd_practical.domain.models import Pattern

TEXT_SUFFIXES = {".xy", ".xye", ".csv", ".txt", ".dat"}
INSTRUMENT_SUFFIXES = {".xrdml", ".raw", ".brml", ".ras", ".rasx", ".fxye", ".gsa", ".gsas", ".gda", ".gss", ".chi"}
DATA_SUFFIXES = TEXT_SUFFIXES | INSTRUMENT_SUFFIXES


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


class _Reader(Protocol):
    def read(self, path: Path) -> Pattern: ...


class AutoPatternReader:
    """Plain text first (fast, no dependencies); instrument formats via `fallback`."""

    def __init__(self, fallback: _Reader | None = None):
        self._text = TextPatternReader()
        self._fallback = fallback

    def read(self, path: Path) -> Pattern:
        if not path.is_file():
            raise FileNotFoundError(f"no such file: {path}")
        if path.suffix.lower() in TEXT_SUFFIXES:
            try:
                return self._text.read(path)
            except ValueError:
                if self._fallback is None:
                    raise
        if self._fallback is None:
            raise ValueError(f"{path.suffix} files need GSAS-II; run `xrdp setup`")
        return self._fallback.read(path)
