from pathlib import Path

import pytest

from xrd_practical.adapters.reference import CifLibrary
from xrd_practical.interfaces.wiring import DEFAULT_REFS


@pytest.fixture(scope="session")
def refs_dir() -> Path:
    return DEFAULT_REFS


@pytest.fixture(scope="session")
def library(refs_dir: Path) -> CifLibrary:
    return CifLibrary(refs_dir)
