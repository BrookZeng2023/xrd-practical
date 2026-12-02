"""HTTPS download with a progress line and optional checksum."""

import hashlib
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

CHUNK = 1 << 20


def fetch(url: str, dest: Path, checksum: str | None = None, label: str = "") -> Path:
    """Download `url` to `dest` atomically; verify `checksum` ("sha256:<hex>" or "md5:<hex>") when given."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "xrd-practical-setup"})
    algo, _, expected = (checksum or "sha256:").partition(":")
    digest = hashlib.new(algo, usedforsecurity=False)
    with (
        urllib.request.urlopen(req, timeout=60) as resp,
        tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp,
    ):
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        while chunk := resp.read(CHUNK):
            tmp.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            _progress(label or dest.name, done, total)
    sys.stderr.write("\n")
    if expected and digest.hexdigest() != expected:
        Path(tmp.name).unlink(missing_ok=True)
        raise RuntimeError(f"{dest.name}: checksum mismatch, download corrupted; run setup again")
    shutil.move(tmp.name, dest)
    return dest


def _progress(label: str, done: int, total: int) -> None:
    mb = done / 1e6
    pct = f" {100 * done / total:5.1f}%" if total else ""
    sys.stderr.write(f"\r  {label}: {mb:7.1f} MB{pct}")
    sys.stderr.flush()
