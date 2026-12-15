from datetime import date

import pytest

from lexideck.srs import State, load_progress, pick_due, review, save_progress

TODAY = date(2026, 1, 10)


def test_interval_sequence_good_answers():
    s = State()
    s = review(s, 4, TODAY)
    assert s.interval == 1 and s.reps == 1
    s = review(s, 4, TODAY)
    assert s.interval == 6 and s.reps == 2
    s = review(s, 4, TODAY)
    assert s.interval == round(6 * s.ease) or s.interval >= 14


def test_lapse_resets_but_keeps_ease():
    s = review(review(State(), 5, TODAY), 5, TODAY)
    ease_before = s.ease
    s = review(s, 1, TODAY)
    assert s.reps == 0 and s.interval == 1 and s.ease == ease_before


def test_ease_never_below_minimum():
    s = State()
    for _ in range(20):
        s = review(s, 3, TODAY)
    assert s.ease >= 1.3


def test_due_date_is_today_plus_interval():
    s = review(State(), 4, TODAY)
    assert s.due == "2026-01-11"


def test_invalid_quality():
    with pytest.raises(ValueError):
        review(State(), 6, TODAY)


def test_progress_roundtrip(tmp_path):
    p = tmp_path / "p.json"
    save_progress(p, {"a": review(State(), 4, TODAY)})
    assert load_progress(p)["a"].interval == 1
    assert load_progress(tmp_path / "missing.json") == {}


def test_pick_due_orders_due_then_new_and_limits_new():
    progress = {
        "old": State(due="2026-01-01", interval=1, reps=1),
        "older": State(due="2025-12-01", interval=1, reps=1),
        "later": State(due="2026-02-01", interval=1, reps=1),
    }
    ids = ["old", "older", "later", "n1", "n2", "n3"]
    assert pick_due(ids, progress, TODAY, new_limit=2) == ["older", "old", "n1", "n2"]
