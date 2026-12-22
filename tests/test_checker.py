from checker import check


def receipt(**changes):
    """A receipt that adds up: 2 x 3.00 + 1 x 4.50 = 10.50; 10.50 - 1.00 + 0.66 = 10.16."""
    base = {
        "merchant": "Test Cafe",
        "date": "2026-10-02",
        "items": [
            {"name": "Coffee", "quantity": 2, "unit_price": 3.00},
            {"name": "Bagel", "quantity": 1, "unit_price": 4.50},
        ],
        "subtotal": 10.50,
        "discount": 1.00,
        "tax": 0.66,
        "total": 10.16,
    }
    base.update(changes)
    return base


def test_receipt_that_adds_up_has_no_problems():
    assert check(receipt()) == []


def test_wrong_total_is_reported_with_the_amount():
    problems = check(receipt(total=10.46))
    assert len(problems) == 1
    assert "total says 10.46" in problems[0]
    assert "off by 0.30" in problems[0]


def test_items_not_matching_subtotal_are_reported():
    problems = check(receipt(subtotal=11.50, total=11.16))
    assert len(problems) == 1
    assert "items add up to 10.50 but subtotal says 11.50 (off by 1.00)" == problems[0]


def test_one_cent_difference_is_allowed():
    assert check(receipt(total=10.17)) == []


def test_two_cent_difference_is_reported():
    assert len(check(receipt(total=10.18))) == 1


def test_missing_discount_counts_as_zero():
    assert check(receipt(discount=None, total=11.16)) == []
    r = receipt(total=11.16)
    del r["discount"]
    assert check(r) == []


def test_negative_discount_is_a_problem():
    problems = check(receipt(discount=-1.00))
    assert any("discount" in p and "negative" in p for p in problems)


def test_date_without_year_is_null_and_fine():
    assert check(receipt(date=None)) == []


def test_malformed_date_is_a_problem():
    problems = check(receipt(date="10/02/2026"))
    assert any("date" in p for p in problems)


def test_check_does_not_change_the_receipt():
    r = receipt(total=99.0)
    before = repr(r)
    check(r)
    assert repr(r) == before
