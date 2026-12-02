"""Where installed third-party programs live (per user, no admin rights needed)."""

import os
import subprocess
import sys
from pathlib import Path

from platformdirs import user_data_path


def app_home() -> Path:
    """`XRDP_HOME` if set, else the platform's per-user data folder for xrd-practical."""
    env = os.environ.get("XRDP_HOME")
    return Path(env).expanduser() if env else user_data_path("xrd-practical", appauthor=False)


def gsas_root() -> Path:
    return app_home() / "gsas2"


def qualx_root() -> Path:
    return app_home() / "qualx"


QUALX_DOMAIN = "com.www-ba-ic-cnr-it-softwareic.qualx"


def qualx_db_root() -> Path:
    """Folder QualX scans for databases: `XRDP_QUALX_DB`, a folder already chosen in QualX (macOS), or ~/QualXDB."""
    env = os.environ.get("XRDP_QUALX_DB")
    if env:
        return Path(env).expanduser()
    if sys.platform == "darwin":
        r = subprocess.run(["defaults", "read", QUALX_DOMAIN, "databases.defaultDir"], capture_output=True, text=True)
        if r.returncode == 0 and Path(r.stdout.strip()).is_dir():
            return Path(r.stdout.strip())
    return Path.home() / "QualXDB"
