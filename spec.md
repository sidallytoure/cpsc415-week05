# Spec

## Intent
[`intent/receipts.md`](intent/receipts.md).

## Components

### Reader (`reader.py`)
- **What it does:** encodes one receipt image as a base64 data URL, sends it with instructions to a vision model through an OpenAI-style `/chat/completions` endpoint, and parses the reply into a dict: `merchant`, `date`, `items` (each `name`, `quantity`, `unit_price`), `subtotal`, `discount`, `tax`, `total`.
- **Language:** Python 3.12+. **Why:** Python's `json` and `base64` handle the request and the reply with no extra code, and it continues Weeks 2–4. Java was the alternative; it would need a JSON library and a build tool.
- **Model:** `gemma3:4b` compared with `qwen2.5vl:3b`, both run locally in Ollama at `http://localhost:11434/v1`. **Why:** the class models (`minimax/minimax-m3`, `xiaomi/mimo-v2.6-flash`) need purchased credits, and on December 22 every free OpenRouter vision model failed (`nemotron-3.5-super-vl:free` and `nemotron-3-nano-omni…:free`: 503; `gemma-4-31b-it:free`, `gemma-4-26b-a4b-it:free`, `particle-1:free`: 429). Both local models accept images and fit in 8 GB of RAM. gemma3 is a general model with vision; qwen2.5-VL is built for documents and text in images, so the comparison is general versus document-focused. Reasoning setting: neither model has a hidden-reasoning mode, so no `reasoning` field is sent (the setup page's per-model knob does not apply).
- **Interfaces:** `python3 reader.py images/receipt-01.png` prints the JSON and the checker's problem lines. Environment: `CHAT_BASE_URL` (default `http://localhost:11434/v1`), `CHAT_MODEL` (default `gemma3:4b`), `OPENROUTER_API_KEY` (only needed for an OpenRouter base URL), `RECEIPT_DIR` for the eval (default `images`).
- **Dependencies:** none at run time beyond the standard library.

### Checker (`checker.py`)
- **What it does:** plain code, no model. Given the reader's dict, returns a list of problem lines. Never changes the data.
- **Language:** Python, same as the reader; it is a pure function that is easy to test.
- **Model:** none.
- **Interfaces:** `check(receipt) -> list[str]`; empty list means no problems.
- **Dependencies:** none.

### Tests and eval
- `tests/test_checker.py`, `tests/test_parse.py`: no model, no key, run in a second.
- `tests/test_eval.py`: reads every image in `RECEIPT_DIR`, calls the reader once per image, compares with `RECEIPT_DIR/expected.json`. Marked `model`; skipped when the model server is down (Ollama not running, or for an OpenRouter base URL, no key set). This replaces the template rule "skipped when no API key is set", which does not fit a local server that needs no key.
- **Dependencies:**
  - `pytest`: runs both kinds of test, marks and skips the model tests, and reports each check by name. By hand we would write our own runner and skip logic.
  - `ruff`: the linter the lab asks us to run (`ruff check .`).

## Behavior
1. A reply that is JSON, or JSON inside prose or a code fence, is parsed by taking the outermost `{…}`.
2. **A reply that is not JSON is a failed read** with an error naming the reply, not a crash. A missing required field is also a failed read.
3. The checker reports `items add up to X but subtotal says Y (off by Z)` when the sum of quantity × unit price differs from the subtotal by more than 1 cent.
4. The checker reports `subtotal − discount + tax = X but total says Y (off by Z)` when that differs from the total by more than 1 cent. **A receipt whose numbers do not add up is reported with the discrepancy**; the data is not changed.
5. The discount is a positive number; a missing or null discount counts as 0. A negative discount is reported as a problem line.
6. **The date is null when the year is not printed**; otherwise `YYYY-MM-DD`. A date in another format is reported as a problem line.
7. The eval passes a receipt when the total (within 1 cent), the number of items, the merchant (ignoring case and punctuation), and the date match `expected.json`, and the checker reports no problems. Each of these is a separate named check.

## Failure handling
- **Ollama not running / model not pulled:** clear error; the eval tests are skipped, not failed, when the server cannot be reached.
- **Not JSON, missing field, wrong type** (for example a total as `"$13.66"`): failed read with the reason. Numbers given as strings like `"13.66"` are converted; anything else is a failed read.
- **The answer key looks wrong:** say so and stop (CLAUDE.md); never edit it.
- **Slow local model:** one call per image, a 180-second timeout per call.

## Cost estimate
Local models: $0. One image is roughly 700–1,000 tokens in and 200–400 out. Five receipts × two models is ten calls, a few minutes on this laptop. On a paid class model the same run would be well under five cents.

## Out of scope
From the intent: fixing numbers, a web page, storing receipts, non-US currency. Also: `response_format` structured output (optional extra in the lab).
