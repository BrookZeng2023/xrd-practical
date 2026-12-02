"""GSAS-II: source at a pinned commit plus the official prebuilt binaries (no compiler needed)."""

import platform
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

from xrd_practical.adapters.setup.download import fetch
from xrd_practical.adapters.setup.paths import gsas_root

GSAS_COMMIT = "660e83b57ea361249c205fb2baf1729b7089a4ca"
SOURCE_URL = f"https://codeload.github.com/AdvancedPhotonSource/GSAS-II/tar.gz/{GSAS_COMMIT}"
BINARY_URL = "https://github.com/AdvancedPhotonSource/GSAS-II-buildtools/releases/download/v1.0.1/{name}.tgz"
NUMPY_TAG = "n2.2"  # binaries built against numpy 2.2 work with any numpy 2.x


def binary_name() -> str:
    """Same naming as GSASIIpath.GetBinaryPrefix, e.g. mac_arm_p3.12_n2.2."""
    plat = {"win32": "win", "darwin": "mac"}.get(sys.platform, "linux")
    machine = platform.machine().lower()
    bits = "arm" if plat == "mac" and machine == "arm64" else "arm64" if machine in ("aarch64", "arm64") else "64"
    return f"{plat}_{bits}_p{sys.version_info.major}.{sys.version_info.minor}_{NUMPY_TAG}"


def installed() -> bool:
    return (gsas_root() / "GSASII" / "GSASIIscriptable.py").exists() and (gsas_root() / "COMMIT").exists()


def install(force: bool = False) -> Path:
    root = gsas_root()
    if installed() and not force and (root / "COMMIT").read_text().strip() == GSAS_COMMIT:
        print(f"GSAS-II already installed: {root}")
        return root
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        src = fetch(SOURCE_URL, t / "gsas2-src.tgz", label="GSAS-II source")
        binaries = fetch(BINARY_URL.format(name=binary_name()), t / "gsas2-bin.tgz", label="GSAS-II binaries")
        with tarfile.open(src) as tf:
            tf.extractall(t / "src", filter="data")
        package = next((t / "src").glob("*/GSASII"))
        if root.exists():
            shutil.rmtree(root)
        root.mkdir(parents=True)
        shutil.copytree(package, root / "GSASII")
        with tarfile.open(binaries) as tf:
            tf.extractall(root / "GSASII", filter="data")
    (root / "COMMIT").write_text(GSAS_COMMIT + "\n")
    print(f"GSAS-II installed: {root}")
    return root
