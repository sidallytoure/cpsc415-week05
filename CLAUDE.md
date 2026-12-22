# Project conventions

<!-- The agent reads this at the start of every session. Keep it short and current.
     Graded: does it reflect how the team actually works? -->

## What this repository is
Week 5 lab: reads a receipt photo with a local vision model (Ollama) into JSON and checks its arithmetic in plain code; tests without a model plus an eval against images/expected.json. Design: [spec.md](spec.md); plan: [plan.md](plan.md).

## Commands
```
.venv/bin/pip install -r requirements-dev.txt     # setup
.venv/bin/pytest -m "not model"                   # no-model tests
CHAT_MODEL=gemma3:4b .venv/bin/pytest -m model -s  # eval (needs ollama serve)
.venv/bin/python reader.py images/receipt-01.png   # run
.venv/bin/ruff check .                             # lint
```

## Conventions
Team conventions (team: Kuany Kuany, Jeevan Gowda Kumaraswamy, Abdel-Rhamane Sidally Toure):
- Python 3.12+. Key only from `OPENROUTER_API_KEY`. This individual lab uses free `:free` models because my account has no credits.
- File names lowercase with underscores; tests `tests/test_<module>.py`.
- Stage files by name when committing; never `git commit -am`.

## Working rules

For an introductory lab, follow its explicitly assigned stages; the full chain below applies to major projects. Week 1 uses its own minimal repository.

- Write or update `intent/` and `spec.md` before code. Get `plan.md` approved before implementing.
- One feature per branch and pull request. Never push to `main` directly.
- Never commit `.env` or `.claude/settings.local.json`.
- This is the Week 5 introductory lab. Stages assigned: intent, spec, plan,
  and tests. No branches or pull requests yet. Commit to main.
- Libraries and build tools are allowed. Name each dependency in spec.md
  under Dependencies, with the reason, before installing it; a hook blocks
  installs that spec.md does not list.
- images/ and images/expected.json are the answer key. Never edit them. If
  a test disagrees with the key, say so and stop.
- Tests live in tests/ (Python) or src/test (Java). Tests that call a model
  are marked and are skipped when the model server cannot be reached (local
  Ollama needs no key; an OpenRouter base URL also needs the key set).

## Common mistakes
Things the agent got wrong before and must not repeat. Add to this list as they happen.
