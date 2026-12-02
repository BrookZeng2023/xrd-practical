"""Small desktop helpers for users who never open a terminal: pick a folder, open the results."""

import os
import subprocess
import sys
from pathlib import Path


def pick_folder(title: str = "选择数据文件夹 / Choose the data folder") -> Path | None:
    try:
        import tkinter
        from tkinter import filedialog
    except ImportError:
        return None
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    chosen = filedialog.askdirectory(title=title, mustexist=True)
    root.destroy()
    return Path(chosen) if chosen else None


LAUNCHER = "XRD 分析"


def desktop_dir() -> Path | None:
    home = Path.home()
    onedrive = [Path(os.environ["OneDrive"]) / "Desktop"] if os.environ.get("OneDrive") else []
    return next((d for d in [*onedrive, home / "Desktop", home / "桌面"] if d.is_dir()), None)


def make_launcher() -> Path | None:
    """Desktop icon that runs `xrdp run --open`: choose a folder, analyse it, show the results."""
    folder = desktop_dir()
    if folder is None or sys.platform not in ("darwin", "win32"):
        return None
    cmd = f'"{sys.executable}" -m xrd_practical.interfaces.cli run --open'
    if sys.platform == "win32":
        path = folder / f"{LAUNCHER}.bat"
        path.write_text(f"@echo off\r\nchcp 65001 >nul\r\n{cmd}\r\npause\r\n", encoding="utf-8")
    else:
        path = folder / f"{LAUNCHER}.command"
        path.write_text(f"#!/bin/sh\n{cmd}\nprintf '\\n按回车关闭 / Press Enter to close'; read _\n", encoding="utf-8")
        path.chmod(0o755)
    return path


def open_path(path: Path) -> None:
    if sys.platform == "win32":
        os.startfile(path)  # type: ignore[attr-defined]  # noqa: S606
    else:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(path)], check=False)
