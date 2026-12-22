import pytest

from reader import ReadError, parse_reply

GOOD = '{"merchant": "Test Cafe", "date": null, "items": [{"name": "Tea", "quantity": 1, "unit_price": 2.5}], "subtotal": 2.5, "discount": 0, "tax": 0, "total": 2.5}'


def test_plain_json_parses():
    r = parse_reply(GOOD)
    assert r["merchant"] == "Test Cafe"
    assert r["total"] == 2.5


def test_json_inside_prose_parses():
    r = parse_reply("Here is the receipt data:\n" + GOOD + "\nLet me know if you need more.")
    assert r["total"] == 2.5


def test_json_in_code_fence_parses():
    r = parse_reply("```json\n" + GOOD + "\n```")
    assert r["items"][0]["name"] == "Tea"


def test_reply_that_is_not_json_is_a_failed_read():
    with pytest.raises(ReadError, match="not JSON"):
        parse_reply("I'm sorry, I can't read this receipt.")


def test_broken_json_is_a_failed_read():
    with pytest.raises(ReadError):
        parse_reply('{"merchant": "Test Cafe", "total": }')


def test_empty_reply_is_a_failed_read():
    with pytest.raises(ReadError):
        parse_reply("")
    with pytest.raises(ReadError):
        parse_reply(None)


def test_missing_field_is_a_failed_read():
    with pytest.raises(ReadError, match="total"):
        parse_reply(GOOD.replace(', "total": 2.5', ""))


def test_number_given_as_string_is_converted():
    r = parse_reply(GOOD.replace('"total": 2.5', '"total": "2.50"'))
    assert r["total"] == 2.5


def test_number_with_dollar_sign_is_a_failed_read():
    with pytest.raises(ReadError, match="total"):
        parse_reply(GOOD.replace('"total": 2.5', '"total": "$2.50"'))
