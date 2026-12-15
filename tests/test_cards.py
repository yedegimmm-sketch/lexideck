import pytest

from lexideck.cards import CardFileError, check_cards, load_cards


def write(tmp_path, text, name="w.csv"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_loads_basic_file(tmp_path):
    p = write(tmp_path, "front,back,article,tags\nHaus,ev,das,nomen a1\n")
    (card,) = load_cards(p)
    assert (card.front, card.back, card.article) == ("Haus", "ev", "das")
    assert card.tags == ("nomen", "a1")


def test_semicolon_and_bom(tmp_path):
    p = tmp_path / "w.csv"
    p.write_bytes("﻿front;back\nHund;köpek\nKatze;kedi\n".encode("utf-8"))
    assert [c.front for c in load_cards(p)] == ["Hund", "Katze"]


def test_missing_column(tmp_path):
    with pytest.raises(CardFileError, match="back"):
        load_cards(write(tmp_path, "front,note\nHaus,x\n"))


def test_empty_cell_reports_line(tmp_path):
    with pytest.raises(CardFileError, match="line 3"):
        load_cards(write(tmp_path, "front,back\nHaus,ev\nTisch,\n"))


def test_blank_lines_ignored(tmp_path):
    cards = load_cards(write(tmp_path, "front,back\nHaus,ev\n\n,\nTisch,masa\n"))
    assert len(cards) == 2


def test_missing_file(tmp_path):
    with pytest.raises(CardFileError, match="not found"):
        load_cards(tmp_path / "nope.csv")


def test_id_is_stable_and_ignores_other_columns(tmp_path):
    a = load_cards(write(tmp_path, "front,back,note\nHaus,ev,x\n"))[0]
    b = load_cards(write(tmp_path, "front,back,note\nHaus,ev,y\n", "b.csv"))[0]
    assert a.id == b.id


def test_check_finds_duplicates_and_bad_examples(tmp_path):
    cards = load_cards(write(tmp_path, "front,back,example\nHaus,ev,Das Haus.\nHaus,ev,Nichts hier\n"))
    warnings = check_cards(cards)
    assert any("Duplicate" in w for w in warnings)
    assert any("example" in w for w in warnings)
