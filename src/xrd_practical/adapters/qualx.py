"""Optional broad search of the COD database through the QualX3 command line (GPL; called, never linked)."""

import os
import re
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from xrd_practical.adapters.setup import qualx as qualx_setup
from xrd_practical.domain.models import Candidate

MAC_APP = Path.home() / "Applications/qualx.app/Contents/MacOS/qualx"

_CARD = re.compile(r"^\s*\[(\d+)\]\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*$")


def find_qualx(explicit: str | None = None) -> Path:
    for cand in (explicit, str(qualx_setup.executable()), shutil.which("qualx"), str(MAC_APP)):
        if cand and Path(cand).is_file():
            return Path(cand)
    raise FileNotFoundError(
        "QualX3 is not installed. Run `xrdp setup` once (or double-click the install script), then try again."
    )


def parse_cards(stdout: str) -> list[Candidate]:
    return [Candidate(*m.groups()) for line in stdout.splitlines() if (m := _CARD.match(line))]


class QualxSearch:
    def __init__(self, binary: Path, timeout: float = 300):
        self._bin = binary
        self._timeout = timeout

    def search(self, pattern_file: Path, elements: Sequence[str]) -> list[Candidate]:
        """Cards whose elements are a subset of `elements` (QualX3 --contains-any)."""
        if not elements:
            raise ValueError("give at least one element to restrict the search")
        cmd = [
            str(self._bin),
            "--nogui",
            "--search",
            "--composition",
            " OR ".join(elements),
            "--contains-any",
            str(pattern_file),
        ]
        env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"} if sys.platform.startswith("linux") else None
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=self._timeout, check=False, env=env)
        if proc.returncode != 0:
            raise RuntimeError(f"QualX3 exited with {proc.returncode}: {proc.stderr.strip()[-300:]}")
        return parse_cards(proc.stdout)
