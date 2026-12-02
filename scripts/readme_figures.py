"""Regenerate docs/images/ from the synthetic demo data (known answers)."""

import shutil
import tempfile
from pathlib import Path

from xrd_practical.interfaces.cli import main

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"


def run() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        data, res = Path(tmp) / "data", Path(tmp) / "res"
        main(["demo", "--out", str(data)])
        main(["run", str(data), "--out", str(res)])
        shutil.copy(res / "figures" / "LiF_002.png", OUT / "scan_fit.png")
        shutil.copy(res / "figures" / "mix_LiF30_NaCl70.png", OUT / "phase_id.png")
        shutil.copy(res / "rietveld" / "mix_LiF30_NaCl70" / "rietveld_fit.png", OUT / "rietveld_fit.png")


if __name__ == "__main__":
    run()
