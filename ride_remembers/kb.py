"""The published KB: one distinct article per intent (L4).

Article names are fixed here; the gate's verdict is checked against this registry (L2), the same
way Get_Issue_Path re-checks the article record in the org.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .config import DATA, SF, steps

GUIDED_ARTICLE = steps()["guided_article"]

# KB id in the file header -> canonical article name.
ARTICLE_NAMES = {
    "SF-KB-1": GUIDED_ARTICLE,
    "SF-KB-2": "Peloton-Bike-Original-No-Power",
    "SF-KB-3": "Peloton-Protection-Plan-Coverage",
    "KB-103": "Peloton-BikePlus-Power-Adapter-Replacement",
}

# Loaded into peloton_kb. Not the kit's 5-step kb_bikeplus_no_power.md (EXPORT_NOTES 1).
KB_FILES = [
    SF / "kb" / "kb_bikeplus_no_power_guided.md",
    SF / "kb" / "kb_bike_original_no_power.md",
    SF / "kb" / "kb_protection_plan.md",
    DATA / "kb" / "kb_power_adapter_and_warranty.md",
]


@dataclass(frozen=True)
class Article:
    kb_id: str
    name: str
    title: str
    intent: str
    guided: bool
    path: Path
    body: str

    def memory_text(self) -> str:
        """Text stored in Cognee: the file, with its canonical name on top."""
        return f"Article: {self.name}\n{self.body}"


def _parse(path: Path) -> Article:
    body = path.read_text()
    header = body.splitlines()[0]
    m = re.match(r"#\s*(\S+)\s*·\s*(.+)", header)
    kb_id, title = m.group(1), m.group(2).strip()
    intent = re.search(r"^Intent:\s*(.+)$", body, re.M).group(1).strip()
    guided = bool(re.search(r"Guided:\s*yes", body))
    return Article(kb_id, ARTICLE_NAMES[kb_id], title, intent, guided, path, body)


@lru_cache
def articles() -> dict[str, Article]:
    return {a.name: a for a in map(_parse, KB_FILES)}


def article_from_text(text: str) -> Article | None:
    """Map a recalled chunk back to its article (by the Article: line or the KB id header)."""
    m = re.search(r"Article:\s*(\S+)", text)
    if m and m.group(1) in articles():
        return articles()[m.group(1)]
    for a in articles().values():
        if re.search(rf"#\s*{re.escape(a.kb_id)}\s*·", text):
            return a
    # A later chunk of a split article: find the article whose text contains it.
    probe = " ".join(text.split())[:200]
    for a in articles().values():
        if probe and probe in " ".join(a.memory_text().split()):
            return a
    return None
