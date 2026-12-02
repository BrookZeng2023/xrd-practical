"""QualX3 (GPL-3.0, IC-CNR) from its official GitHub release, plus the COD database from Zenodo."""

import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from xrd_practical.adapters.setup.download import fetch
from xrd_practical.adapters.setup.paths import app_home, qualx_db_root, qualx_root

RELEASE = "https://github.com/ccorrado71/qualx3/releases/download/v1.1.0/"
ASSETS = {
    "darwin": ("qualx-1.1.0-arm64.dmg", "sha256:2edff613d6bd1ad833dd334b5bb2ac8ccb6dca3bf84a1cc62c0025bef953fd0b"),
    "linux": ("qualx-1.1.0-x86_64.AppImage", "sha256:7206d843e4f5ebd5635ec509213fe5cb7739ae5376bcbf5f561774c2d86e17fc"),
    "win32": ("qualx3-1.1.0-win64.exe", "sha256:91f4c245150e57d1c242509cd3778658529c7b7584142d1818f735d75adb8899"),
}
COD_URL = "https://zenodo.org/api/records/23297507/files/cod_inorg.zip/content"
COD_MD5 = "md5:1dfabaa994de364344628043f6dfe811"
EXECUTABLE = {
    "darwin": Path("qualx.app/Contents/MacOS/qualx"),
    "linux": Path("squashfs-root/AppRun"),
    "win32": Path("bin/qualx.exe"),
}


def platform_key() -> str:
    return sys.platform if sys.platform in ASSETS else "linux"


def executable() -> Path:
    return qualx_root() / EXECUTABLE[platform_key()]


def install(force: bool = False) -> Path:
    exe = executable()
    if exe.exists() and not force:
        print(f"QualX3 already installed: {exe}")
        return exe
    if platform_key() == "darwin" and platform.machine() != "arm64":
        raise RuntimeError("QualX3 ships for Apple-silicon Macs only; on an Intel Mac use `xrdp setup --no-qualx`")
    name, checksum = ASSETS[platform_key()]
    with tempfile.TemporaryDirectory() as tmp:
        pkg = fetch(RELEASE + name, Path(tmp) / name, checksum, label="QualX3")
        if qualx_root().exists():
            shutil.rmtree(qualx_root())
        qualx_root().mkdir(parents=True)
        {"darwin": _install_dmg, "linux": _install_appimage, "win32": _install_ifw}[platform_key()](pkg)
    print(f"QualX3 installed: {exe}")
    return exe


def _install_dmg(dmg: Path) -> None:
    mount = Path(tempfile.mkdtemp())
    subprocess.run(
        ["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", str(mount), str(dmg)],
        check=True,
        capture_output=True,
    )
    try:
        app = next(mount.glob("*.app"))
        subprocess.run(["ditto", str(app), str(qualx_root() / "qualx.app")], check=True)
    finally:
        subprocess.run(["hdiutil", "detach", str(mount)], check=False, capture_output=True)


def _install_appimage(image: Path) -> None:
    image.chmod(0o755)
    subprocess.run([str(image), "--appimage-extract"], cwd=qualx_root(), check=True, capture_output=True)


def _install_ifw(installer: Path) -> None:
    """Qt Installer Framework command-line install into a per-user folder."""
    cmd = [
        str(installer),
        "install",
        "--root",
        str(qualx_root()),
        "--accept-licenses",
        "--accept-messages",
        "--default-answer",
        "--confirm-command",
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def has_database() -> bool:
    return any(qualx_db_root().rglob("*.sq")) if qualx_db_root().exists() else False


def install_database(force: bool = False) -> Path:
    target = qualx_db_root() / "cod_inorg"
    if has_database() and not force:
        print(f"QualX database already present: {qualx_db_root()}")
        return qualx_db_root()
    app_home().mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=app_home()) as tmp:  # same disk as the target, so the move is cheap
        z = fetch(COD_URL, Path(tmp) / "cod_inorg.zip", COD_MD5, label="COD database (cod_inorg)")
        with zipfile.ZipFile(z) as zf:
            zf.extractall(Path(tmp) / "x")
        found = next((Path(tmp) / "x").rglob("cod_inorg.sq")).parent
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(found), target)
    print(f"COD database installed: {target}")
    return target
