"""Spaced repetition with the classic SM-2 algorithm.

Each card has a state: ease factor, interval in days, repetition count and
due date. After every review the learner gives a quality grade 0-5.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, Iterable, List, Union

MIN_EASE = 1.3


@dataclass
class State:
    ease: float = 2.5
    interval: int = 0
    reps: int = 0
    due: str = ""  # ISO date; empty = never reviewed (new card)


def review(state: State, quality: int, today: date) -> State:
    """Return the new state after answering with ``quality`` (0-5)."""
    if not 0 <= quality <= 5:
        raise ValueError("quality must be between 0 and 5")

    ease, interval, reps = state.ease, state.interval, state.reps
    if quality < 3:
        # Lapse: start over, keep the ease factor (as in the SM-2 paper).
        reps, interval = 0, 1
    else:
        if reps == 0:
            interval = 1
        elif reps == 1:
            interval = 6
        else:
            interval = max(1, round(interval * ease))
        reps += 1
        miss = 5 - quality
        ease = max(MIN_EASE, ease + 0.1 - miss * (0.08 + miss * 0.02))

    return State(ease=ease, interval=interval, reps=reps,
                 due=(today + timedelta(days=interval)).isoformat())


def load_progress(path: Union[str, Path]) -> Dict[str, State]:
    path = Path(path)
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {cid: State(**s) for cid, s in raw.items()}


def save_progress(path: Union[str, Path], progress: Dict[str, State]) -> None:
    data = {cid: asdict(s) for cid, s in progress.items()}
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def pick_due(card_ids: Iterable[str], progress: Dict[str, State],
             today: date, new_limit: int = 10) -> List[str]:
    """Due reviews first (oldest due date first), then up to ``new_limit`` new cards."""
    due, new = [], []
    for cid in card_ids:
        st = progress.get(cid)
        if st is None or not st.due:
            new.append(cid)
        elif date.fromisoformat(st.due) <= today:
            due.append((st.due, cid))
    due.sort()
    return [cid for _, cid in due] + new[:new_limit]
