import zipfile
from datetime import date

import pytest

from lexideck.cards import load_cards
from lexideck.cli import main
from lexideck.quiz import run_quiz
from lexideck.srs import load_progress

CSV = "front,back,article,example\nHaus,ev,das,Das Haus ist groß.\nTisch,masa,der,Der Tisch ist braun.\n"


@pytest.fixture
def vocab(tmp_path):
    p = tmp_path / "w.csv"
    p.write_text(CSV, encoding="utf-8")
    return p


def scripted(answers):
    it = iter(answers)
    return lambda _prompt: next(it)


def test_quiz_updates_progress(vocab, tmp_path):
    cards = load_cards(vocab)
    prog = tmp_path / "p.json"
    out = []
    # reveal, grade 3 (good) for both cards
    result = run_quiz(cards, prog, today=date(2026, 1, 10), shuffle=False,
                      input_fn=scripted(["", "3", "", "3"]), print_fn=out.append)
    assert result == {"reviewed": 2, "remaining": 0}
    saved = load_progress(prog)
    assert len(saved) == 2 and all(s.interval == 1 for s in saved.values())


def test_quiz_quit_keeps_partial_progress(vocab, tmp_path):
    cards = load_cards(vocab)
    prog = tmp_path / "p.json"
    result = run_quiz(cards, prog, today=date(2026, 1, 10), shuffle=False,
                      input_fn=scripted(["", "4", "", "q"]), print_fn=lambda _: None)
    assert result == {"reviewed": 1, "remaining": 1}
    assert len(load_progress(prog)) == 1


def test_quiz_rejects_bad_grade_then_accepts(vocab, tmp_path):
    cards = load_cards(vocab)[:1]
    out = []
    run_quiz(cards, tmp_path / "p.json", today=date(2026, 1, 10), shuffle=False,
             input_fn=scripted(["", "9", "2"]), print_fn=out.append)
    assert any("Please type" in line for line in out)


def test_nothing_due_second_time(vocab, tmp_path):
    cards = load_cards(vocab)
    prog = tmp_path / "p.json"
    run_quiz(cards, prog, today=date(2026, 1, 10), shuffle=False,
             input_fn=scripted(["", "3", "", "3"]), print_fn=lambda _: None)
    result = run_quiz(cards, prog, today=date(2026, 1, 10), shuffle=False,
                      input_fn=scripted([]), print_fn=lambda _: None)
    assert result["reviewed"] == 0


def test_cli_check_ok_and_error(vocab, tmp_path, capsys):
    assert main(["check", str(vocab)]) == 0
    assert main(["check", str(tmp_path / "nope.csv")]) == 1
    assert "not found" in capsys.readouterr().err


def test_cli_build_creates_apkg(vocab, tmp_path):
    pytest.importorskip("genanki")
    out = tmp_path / "deck.apkg"
    assert main(["build", str(vocab), "-o", str(out), "-n", "Test"]) == 0
    assert zipfile.is_zipfile(out)
    assert "collection.anki2" in zipfile.ZipFile(out).namelist()
