# Contributing

Thanks for helping! Small, focused pull requests are easiest to review.

```bash
git clone <your fork>
cd lexideck
pip install -e ".[dev]"
pytest
```

Guidelines

- Add or update a test for every behaviour change.
- Keep the core (`cards`, `srs`, `quiz`) free of third-party dependencies; only `anki.py` may import `genanki`.
- Vocabulary files are the user's own material: the tool converts and schedules it, it never invents or rewrites content.

Good first issues: more card templates (e.g. cloze), Markdown input, a `stats` command, support for other article colour schemes (French le/la, Spanish el/la).
