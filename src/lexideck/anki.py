"""Export cards to an Anki package (.apkg). Needs the optional ``genanki`` extra."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import List, Union

from .cards import Card

CSS = """
.card { font-family: Arial, sans-serif; font-size: 22px; text-align: center; }
.word { font-size: 34px; margin: 12px 0; }
.example { color: #666; font-style: italic; margin-top: 14px; }
.note { color: #888; font-size: 16px; margin-top: 8px; }
.art { font-size: 20px; font-weight: bold; }
.art-der { color: #1f6feb; }
.art-die { color: #d1242f; }
.art-das { color: #1a7f37; }
"""

FRONT_HTML = '<div class="word"><span class="art art-{{Article}}">{{Article}}</span> {{Front}}</div>'
BACK_ANSWER = (
    '{{FrontSide}}<hr id="answer"><div class="word">{{Back}}</div>'
    '<div class="example">{{Example}}</div><div class="note">{{Note}}</div>'
)
REV_FRONT = '<div class="word">{{Back}}</div>'
REV_ANSWER = (
    '{{FrontSide}}<hr id="answer"><div class="word">'
    '<span class="art art-{{Article}}">{{Article}}</span> {{Front}}</div>'
    '<div class="example">{{Example}}</div><div class="note">{{Note}}</div>'
)


def _stable_id(text: str) -> int:
    # Anki wants ids in a 31-bit-ish positive range.
    return int(hashlib.sha1(text.encode("utf-8")).hexdigest()[:8], 16) % (1 << 30) + (1 << 30)


def build_deck(cards: List[Card], deck_name: str, out_path: Union[str, Path],
               reverse: bool = True) -> Path:
    try:
        import genanki
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Anki export needs the 'genanki' package: pip install \"lexideck[anki]\""
        ) from exc

    templates = [{"name": "Front -> Back", "qfmt": FRONT_HTML, "afmt": BACK_ANSWER}]
    if reverse:
        templates.append({"name": "Back -> Front", "qfmt": REV_FRONT, "afmt": REV_ANSWER})

    model = genanki.Model(
        _stable_id("lexideck-model-v1"),
        "Lexideck Vocabulary",
        fields=[{"name": n} for n in ("Front", "Back", "Article", "Example", "Note")],
        templates=templates,
        css=CSS,
    )

    class _Note(genanki.Note):
        @property
        def guid(self):  # same word pair -> same note, so re-importing updates it
            return genanki.guid_for(self.fields[0], self.fields[1])

    deck = genanki.Deck(_stable_id(f"deck:{deck_name}"), deck_name)
    for c in cards:
        deck.add_note(_Note(model=model,
                            fields=[c.front, c.back, c.article, c.example, c.note],
                            tags=list(c.tags)))

    out_path = Path(out_path)
    genanki.Package(deck).write_to_file(str(out_path))
    return out_path
