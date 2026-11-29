"""The download lists in the API and the dashboard must name the same queryable marts."""

from __future__ import annotations

import re
from pathlib import Path

from whyline.sync.constants import ALLOWLISTED_MARTS

ROOT = Path(__file__).resolve().parents[1]


def _block(path: str, start: str, end: str = "]") -> list[str]:
    text = (ROOT / path).read_text()
    body = text[text.index(start) + len(start) :]
    body = body[: body.index(end)]
    return re.findall(r'"(mart_[a-z0-9_]+)"', body)


def test_download_lists_match_and_are_queryable() -> None:
    api = _block("api/routers/downloads.py", "MART_OPTIONS: list[tuple[str, str]] = [")
    web = _block("frontend/src/components/ui/DownloadPanel.tsx", "const MART_OPTIONS")
    assert api == web
    assert set(api) <= set(ALLOWLISTED_MARTS)


def test_dated_download_lists_match() -> None:
    api = _block("api/routers/downloads.py", "DATED_MARTS = frozenset(", "\n)")
    web = _block("frontend/src/components/ui/DownloadPanel.tsx", "const DATED_MARTS")
    assert api == web
