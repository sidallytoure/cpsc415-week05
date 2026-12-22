import re

TOLERANCE = 0.01  # numbers "add up" when they are within 1 cent


def close(a, b):
    return abs(a - b) <= TOLERANCE + 1e-9


def check(receipt):
    """Return one line per problem found in a receipt. Never changes the receipt."""
    problems = []

    items_sum = sum(item["quantity"] * item["unit_price"] for item in receipt["items"])
    subtotal = receipt["subtotal"]
    if not close(items_sum, subtotal):
        problems.append(
            f"items add up to {items_sum:.2f} but subtotal says {subtotal:.2f} (off by {abs(items_sum - subtotal):.2f})"
        )

    discount = receipt.get("discount") or 0
    if discount < 0:
        problems.append(f"discount is negative ({discount:.2f}); it should be a positive amount that is subtracted")

    tax = receipt.get("tax") or 0
    expected_total = subtotal - discount + tax
    total = receipt["total"]
    if not close(expected_total, total):
        problems.append(
            f"subtotal - discount + tax = {expected_total:.2f} but total says {total:.2f} (off by {abs(expected_total - total):.2f})"
        )

    date = receipt.get("date")
    if date is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(date)):
        problems.append(f"date {date!r} is not YYYY-MM-DD (or null when the year is not printed)")

    return problems
