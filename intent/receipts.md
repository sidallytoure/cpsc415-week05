# Intent: receipt reader

## Goal
A command-line program that takes one image of a receipt, asks a vision model to read it into JSON (merchant, date, items with quantity and unit price, subtotal, discount, tax, total), and then checks in plain code that the numbers add up. It prints the data and one line per problem it finds. It reports problems; it never fixes them.

## Who it is for
Me, for this class: it shows how far a vision model's reading of a receipt can be trusted, and catches the misreads with arithmetic instead of trusting the model.

## Constraints
- Python. Libraries allowed if named in the spec with a reason (pytest for tests).
- Vision models run locally in Ollama, because the free OpenRouter vision models were unavailable (503 and 429) and my account has no credits. Two models are compared.
- The answer key `images/expected.json` and the images are never edited.
- Money: two numbers "add up" when they are within 1 cent.
- Discount: a positive number that is subtracted: total = subtotal − discount + tax. No discount is 0.
- Date: `YYYY-MM-DD`, or null when the receipt does not print the year.
- Items add up when the sum of quantity × unit price matches the subtotal.
- The eval compares merchant names ignoring capitalization and punctuation.
- A report is one line per problem, for example `items add up to 12.66 but subtotal says 13.66 (off by 1.00)`.

## Not in scope
- Fixing or guessing corrected numbers.
- Batch processing beyond the eval; a web page; storing receipts.
- Currency other than US dollars.

## Success looks like
1. On the five course receipts, the totals, item counts, merchants, and dates match `images/expected.json`, and the checker reports no problems.
2. A receipt whose numbers do not add up gets a problem line saying by how much.
3. A reply that is not JSON is a failed read with an error, not a crash.

## Open questions
None. Resolved in review: items are checked as quantity × unit price; merchant names match ignoring case and punctuation.

**Approved by:** Abdel-Rhamane Sidally Touré, December 22, 2026
