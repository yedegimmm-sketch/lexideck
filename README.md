# lexideck

Turn a plain vocabulary list into an **Anki deck**, or practise it right in the terminal with **spaced repetition** (SM-2). Works for any language pair; German nouns get colour-coded articles (der / die / das).

- No account, no cloud, no tracking: your word list stays a CSV file you own.
- Zero dependencies for the core. `genanki` is only needed for Anki export.
- Re-importing an edited deck updates existing Anki notes instead of duplicating them.

*Türkçe özet için [README.tr.md](README.tr.md).*

## Install

```bash
pip install "lexideck[anki]"      # with Anki export
pip install lexideck              # terminal quiz only
```

## Vocabulary file

A CSV/TSV with a header row. `front` and `back` are required.

| column | meaning |
|---|---|
| `front`, `back` | the word and its translation |
| `article` | optional (`der`/`die`/`das` are colour-coded in Anki) |
| `example` | optional example sentence |
| `note` | optional note |
| `tags` | optional, space-separated |

See [`examples/german_basics.csv`](examples/german_basics.csv).

## Use

```bash
lexideck check examples/german_basics.csv     # find duplicates / bad examples
lexideck build examples/german_basics.csv -n "German basics"   # -> .apkg for Anki
lexideck quiz  examples/german_basics.csv     # terminal practice, progress saved next to the file
lexideck quiz  examples/german_basics.csv --reverse --new 5
```

During a quiz, reveal the answer with Enter and grade yourself: `1` again, `2` hard, `3` good, `4` easy, `q` quit & save.

## How scheduling works

Each card follows the classic SM-2 algorithm: good answers push the next review further out (1 day, 6 days, then multiplied by the card's ease factor); a failed answer resets the card to 1 day. Progress is stored in `<file>.progress.json`.

## Development

```bash
pip install -e ".[dev]"
pytest
```

MIT licensed. Contributions welcome, see [CONTRIBUTING.md](CONTRIBUTING.md).
