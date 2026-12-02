"""Instrument formats (PANalytical .xrdml, Bruker .raw/.brml, Rigaku .ras/.rasx, GSAS ...) via GSAS-II."""

import contextlib
import io
from pathlib import Path

import numpy as np

from xrd_practical.adapters.gsas_env import load_gsas
from xrd_practical.domain.models import Pattern


class GsasPatternReader:
    def read(self, path: Path) -> Pattern:
        g2 = load_gsas()
        with contextlib.redirect_stdout(io.StringIO()):  # GSAS-II importers are chatty
            g2.LoadG2fil()
            try:
                readers = g2.import_generic(str(path), g2.Readers["Pwdr"])
            except Exception as exc:
                raise ValueError(f"{path.name}: no GSAS-II importer could read this file ({exc})") from exc
        if not readers:
            raise ValueError(f"{path.name}: no GSAS-II importer could read this file")
        x, y = (np.asarray(readers[0].powderdata[i], dtype=float) for i in (0, 1))  # first scan/bank
        keep = np.isfinite(x) & np.isfinite(y)
        return Pattern(name=path.stem, two_theta=x[keep], counts=y[keep])
