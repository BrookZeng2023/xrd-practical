"""Locate and import GSAS-II: an installed package, or the copy `xrdp setup` downloaded."""

import contextlib
import importlib
import io
import sys
from types import ModuleType

from xrd_practical.adapters.setup.paths import gsas_root

INSTALL_HINT = "GSAS-II is not installed. Run `xrdp setup` once (or double-click the install script), then try again."


class GsasUnavailable(RuntimeError):
    pass


def _import() -> ModuleType:
    with contextlib.redirect_stdout(io.StringIO()):  # GSAS-II prints config notes on import
        return importlib.import_module("GSASII.GSASIIscriptable")


def load_gsas() -> ModuleType:
    """Return GSASII.GSASIIscriptable, adding the setup-installed copy to sys.path if needed."""
    try:
        return _import()
    except ImportError:
        pass
    root = str(gsas_root())
    if (gsas_root() / "GSASII").is_dir() and root not in sys.path:
        sys.path.append(root)
        try:
            return _import()
        except ImportError as exc:
            raise GsasUnavailable(f"{INSTALL_HINT}\n(found {root} but import failed: {exc})") from exc
    raise GsasUnavailable(INSTALL_HINT)
