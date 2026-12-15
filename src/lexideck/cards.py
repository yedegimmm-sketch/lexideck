"""Reading and validating vocabulary files.

A vocabulary file is a CSV/TSV with a header row. Required columns:
``front`` and ``back``. Optional: ``article``, ``example``, ``note``, ``tags``
(tags are separated by spaces, like in Anki).
"""

from __future__ import annotations

import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple, Union

REQUIRED = ("front", "back")
OPTIONAL = ("article", "example", "note", "tags")


class CardFileError(ValueError):
    """Raised when a vocabulary file cannot be used."""


@dataclass(frozen=True)
class Card:
    front: str
    back: str
    article: str = ""
    example: str = ""
    note: str = ""
    tags: Tuple[str, ...] = ()

    @property
    def id(self) -> str:
        """Stable id: the same word pair always gets the same id, so
        progress and Anki notes survive edits to other columns."""
        raw = f"{self.front}\x1f{self.back}".encode("utf-8")
        return hashlib.sha1(raw).hexdigest()[:12]


def load_cards(path: Union[str, Path]) -> List[Card]:
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise CardFileError(f"File not found: {path}") from None

    if not text.strip():
        raise CardFileError(f"{path} is empty")

    try:
        dialect = csv.Sniffer().sniff(text[:2048], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel

    rows = list(csv.reader(text.splitlines(), dialect))
    headers = [h.strip().lower() for h in rows[0]]
    missing = [c for c in REQUIRED if c not in headers]
    if missing:
        raise CardFileError(
            f"{path}: missing required column(s): {', '.join(missing)} "
            f"(found: {', '.join(headers)})"
        )

    cards: List[Card] = []
    for lineno, row in enumerate(rows[1:], start=2):
        if not any(cell.strip() for cell in row):
            continue  # blank line
        data = {h: (row[i].strip() if i < len(row) else "") for i, h in enumerate(headers)}
        if not data["front"] or not data["back"]:
            raise CardFileError(f"{path}, line {lineno}: 'front' and 'back' must not be empty")
        cards.append(
            Card(
                front=data["front"],
                back=data["back"],
                article=data.get("article", ""),
                example=data.get("example", ""),
                note=data.get("note", ""),
                tags=tuple(data.get("tags", "").split()),
            )
        )
    if not cards:
        raise CardFileError(f"{path} has a header but no cards")
    return cards


def check_cards(cards: List[Card]) -> List[str]:
    """Return human-readable warnings (an empty list means all good)."""
    warnings: List[str] = []
    seen = {}
    for c in cards:
        key = (c.article.lower(), c.front.lower())
        if key in seen:
            warnings.append(f"Duplicate entry: '{c.front}' appears more than once")
        seen[key] = c
        if c.example and c.front.lower() not in c.example.lower():
            warnings.append(f"'{c.front}': the example sentence does not contain the word")
    return warnings
