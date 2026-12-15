"""Terminal quiz built on SM-2."""

from __future__ import annotations

import random
from datetime import date
from pathlib import Path
from typing import Callable, Dict, List, Optional, Union

from .cards import Card
from .srs import State, load_progress, pick_due, review, save_progress

# Button -> SM-2 quality
GRADES = {"1": 1, "2": 3, "3": 4, "4": 5}
MENU = "[1] again  [2] hard  [3] good  [4] easy  [q] quit"


def _prompt_and_answer(card: Card, reverse: bool):
    if reverse:
        return card.back, f"{card.article} {card.front}".strip()
    return card.front, card.back


def run_quiz(
    cards: List[Card],
    progress_path: Union[str, Path],
    today: Optional[date] = None,
    new_limit: int = 10,
    reverse: bool = False,
    shuffle: bool = True,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
) -> Dict[str, int]:
    """Run one session. Returns counts: {"reviewed": n, "remaining": m}."""
    today = today or date.today()
    by_id = {c.id: c for c in cards}
    progress = load_progress(progress_path)

    queue = pick_due(by_id.keys(), progress, today, new_limit)
    if shuffle:
        random.shuffle(queue)
    if not queue:
        print_fn("Nothing due today. Come back tomorrow!")
        return {"reviewed": 0, "remaining": 0}

    reviewed = 0
    for cid in queue:
        card = by_id[cid]
        question, answer = _prompt_and_answer(card, reverse)
        print_fn(f"\n[{reviewed + 1}/{len(queue)}]  {question}")
        input_fn("   (press Enter to reveal) ")
        print_fn(f"   -> {answer}")
        if card.example:
            print_fn(f"      {card.example}")
        if card.note:
            print_fn(f"      note: {card.note}")

        while True:
            choice = input_fn(f"   {MENU}: ").strip().lower()
            if choice == "q" or choice in GRADES:
                break
            print_fn("   Please type 1, 2, 3, 4 or q.")
        if choice == "q":
            break

        state = progress.get(cid, State())
        progress[cid] = review(state, GRADES[choice], today)
        reviewed += 1
        save_progress(progress_path, progress)  # save after every card
    remaining = len(queue) - reviewed
    print_fn(f"\nSession finished: {reviewed} reviewed, {remaining} left.")
    return {"reviewed": reviewed, "remaining": remaining}
