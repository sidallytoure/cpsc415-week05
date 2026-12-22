# Plan

## Files to create or change
| File | Purpose |
|---|---|
| `requirements-dev.txt` | `pytest`, `ruff` (named in spec.md) |
| `.gitignore` | Add `.venv/`, `.pytest_cache/`, `.ruff_cache/` |
| `checker.py` | `check(receipt) -> list[str]`: the arithmetic and format rules |
| `reader.py` | `parse_reply(text)`, `read_receipt(path)`, and a command line |
| `tests/test_checker.py` | No-model tests of every checker rule |
| `tests/test_parse.py` | No-model tests of reply parsing |
| `tests/test_eval.py` | The eval: every image vs `expected.json`, one model call per image; skipped when the server is down |
| `tests/conftest.py` | Registers the `model` mark |
| `CHECKS.md`, `README.md` | Results, step-4 record, own receipts |

## Order of work
Each code step is tests first: write the tests, run them and show them failing (red), then the code, then run again (green).
1. **Set up:** virtual environment, install `pytest` and `ruff` from `requirements-dev.txt`; `pytest` runs and finds no tests.
2. **Checker:** `tests/test_checker.py` red, then `checker.py`, green.
3. **Parser:** `tests/test_parse.py` red, then `parse_reply` in `reader.py`, green.
4. **Reader:** `read_receipt` (the vision call) and the command line; try it on `receipt-01.png`.
5. **Eval:** `tests/test_eval.py`; run on `gemma3:4b`, then change only `CHAT_MODEL` to `qwen2.5vl:3b`.
6. **Lint:** `ruff check .`, record findings.
7. **Step 4 of the lab** (you change the key by hand, then ask me to make the test pass), then your own receipts, `CHECKS.md`, `README.md`.

## Risks
- **The model reads a number wrong.** That is what the checker is for: a misread total or item price shows up as a problem line, and the eval fails that receipt. Recorded, not hidden.
- **The model is right and `expected.json` is wrong.** I do not touch the key (the hook also blocks it). I report the disagreement, with what the image shows, and stop for you to decide.
- **Prose around the JSON.** Small local models often add a sentence. Parsing takes the outermost `{…}` (behavior 1); tested in step 3.
- **Discount sign.** A model may return `-2.00` for a discount. The spec says positive; the checker reports a negative discount instead of silently flipping it. This may fail a receipt and is recorded as spec ambiguity, not a misread.
- **Slow or out-of-memory local model.** 8 GB of RAM; one model loaded at a time. 180-second timeout per image.
- **Calling the model once per check.** That would be 4× slower. The eval reads each image once (a cached fixture) and runs its named checks on the cached result.

## Proof
**Tests that need no model or key** (`pytest -m "not model"`). They prove the checker and parser are right on hand-written inputs, independent of any model:
- a receipt that adds up gives no problems;
- a wrong total gives a problem line with the amount;
- items that don't match the subtotal give a problem line;
- a 1-cent difference is allowed, a 2-cent one is not;
- missing discount counts as 0; a negative discount is a problem;
- a date without a year (null) is fine; a malformed date is a problem;
- a plain JSON reply, JSON inside prose, and JSON in a code fence all parse; a non-JSON reply and a missing field are failed reads, not crashes.

Shown red before the code, then green.

**The eval, which needs the model server** (`pytest -m model`). It proves how well each model reads the five real images: per receipt, total, item count, merchant, date, and "checker reports no problems", compared with `images/expected.json`. Run on both models; results with tokens in and out per receipt go in `CHECKS.md`. Every failed check prints both values (for example `total: model read 13.96, key says 13.66`), and each failure is labelled model misread, spec ambiguity, or key wrong after looking at the image.

**Lint:** `ruff check .` output recorded.

## Questions asked before approval
**What does the eval compare against, and what if the model is right and `expected.json` is wrong?** It compares with `images/expected.json`, written by the course. If the key is wrong, the eval shows a false FAIL; nobody edits the key (rule and hook). The plan did not say how to tell the difference. **Correction made:** each failed check prints both the model's value and the key's value, and `CHECKS.md` labels every failure after looking at the image: model misread, spec ambiguity, or key wrong.

**Why pytest, and what would we write by hand without it?** A runner that finds tests, assertion messages, marking model tests and skipping them when Ollama is down, and a cached fixture so each image is read once. pytest gives all of that (`-m model` / `-m "not model"`, `pytest.skip`, fixtures) for one dependency already listed in the spec. No change.

## Subagents and parallel work
None.

**Approved by:** Abdel-Rhamane Sidally Touré, December 22, 2026
