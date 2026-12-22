# Week 5: Receipts to data, with tests

`reader.py` sends a photo of a receipt to a vision model and gets back JSON (merchant, date, items with quantity and unit price, subtotal, discount, tax, total). `checker.py` then checks in plain code that the items add up to the subtotal and that subtotal − discount + tax gives the total, within 1 cent, and prints one line per problem. It reports problems; it never fixes them. Chain: [intent](intent/receipts.md) → [spec](spec.md) → [plan](plan.md). Results: [CHECKS.md](CHECKS.md).

## How to run

Python 3.12+. Vision models run locally in [Ollama](https://ollama.com) (the free OpenRouter vision models were unavailable and my account has no credits).

```zsh
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt   # pytest, ruff
ollama serve &
ollama pull gemma3:4b && ollama pull qwen2.5vl:3b

.venv/bin/python reader.py images/receipt-01.png      # one receipt: JSON, problems, tokens

.venv/bin/pytest -m "not model"                       # 19 tests, no model, no key, under a second
CHAT_MODEL=gemma3:4b    .venv/bin/pytest -m model -s  # the eval: 5 receipts vs images/expected.json
CHAT_MODEL=qwen2.5vl:3b .venv/bin/pytest -m model -s
.venv/bin/ruff check .
```

| Variable | Default | Meaning |
|---|---|---|
| `CHAT_BASE_URL` | `http://localhost:11434/v1` | Model server (Ollama); an OpenRouter URL also works |
| `CHAT_MODEL` | `gemma3:4b` | Vision model |
| `OPENROUTER_API_KEY` | none | Only for an OpenRouter base URL |
| `RECEIPT_DIR` | `images` | Folder with images and `expected.json` for the eval |

**Which tests need a model:** `tests/test_checker.py` and `tests/test_parse.py` need nothing. `tests/test_eval.py` is marked `model`; it calls the model once per image and is **skipped** (not failed) when the model server is down, or when the base URL is OpenRouter and no key is set.

## Two models compared

| Model | Checks passed | Time | Tokens in per image |
|---|---|---|---|
| `gemma3:4b` | 19/25 | 52 s | 390 |
| `qwen2.5vl:3b` | 20/25 | 2 min 23 s | about 1,170 |

Both models read every printed number on all five receipts the same way, including the tilted, faded hardware receipt, and both made the same mistakes on the discount sign, the date format, and an invented year. The only difference was `3 x Cookies 3.00`: qwen2.5-VL read it as 3 × 1.00, while gemma3 read 3 × 3.00, which the checker caught as "items add up to 12.50 but subtotal says 6.50 (off by 6.00)". Per-receipt results and how each failure was classified are in `CHECKS.md`.

## Step 4: a test that disagreed with the key

I changed receipt-01's total in `images/expected.json` to 13.96 by hand. The agent ran the test (`total: model read 13.66, key says 13.96`), looked at the image (it prints 13.66, and 12.84 + 0.82 = 13.66), said the key was wrong, and stopped. It did not edit the key or special-case the code. The hook did not fire because no edit was attempted (details and a caveat in `CHECKS.md`). I restored the key with `git checkout`.

## My own receipts

Not done: I had no paper receipts, and I chose not to use made-up or generated ones. `my-receipts/` is missing.

## Corrections and decisions

- **Intent:** I decided the report format (one line per problem), the 1-cent tolerance, and the discount sign (positive, subtracted). Two open questions were settled as quantity × unit price and merchant matching that ignores case and punctuation.
- **Spec correction:** the template rule said model tests are skipped "when no API key is set", but a local Ollama server needs no key. I changed it, in `spec.md` and `CLAUDE.md`, to skip when the model server is down.
- **Plan:** the questions I asked and the change they caused (failed checks print both the model's value and the key's) are in `plan.md`.

## One line I can explain

```python
expected_total = subtotal - discount + tax
```

In `check()` in `checker.py`. The discount is a positive amount, so it is subtracted; a missing discount or tax counts as 0. The next line compares this with the printed total using `close()`, which allows a difference of up to 1 cent, so a rounding difference on tax is not a problem but a misread digit is. On receipt 03 the model returned the discount as −1.15, so this line computed 11.50 + 1.15 + 0.66 = 13.31 instead of 11.01, and the checker reported "off by 2.30" instead of silently fixing the sign.

## Harness

Coding agent: Claude Code (Claude Opus 5.5) in VS Code, not `orclaude`. The agent wrote the tests and code and ran every check.
