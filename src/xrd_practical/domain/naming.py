"""Conventions for recognising measurement files. Pure functions."""

import re

_HKL = re.compile(r"(?:^|[_\-\s])\(?(\d)(\d)(\d)\)?(?=$|[_\-\s.])")
SCAN_MAX_SPAN = 10.0  # degrees; wider patterns are treated as powder scans


def parse_hkl(stem: str) -> tuple[int, int, int] | None:
    """`LiF_002`, `sampleA-004`, `LiF (204)` -> (h, k, l); None if the name carries no index."""
    m = _HKL.search(stem)
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def is_peak_scan(span_deg: float) -> bool:
    return span_deg < SCAN_MAX_SPAN
