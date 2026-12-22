import json
import os
import re
import urllib.request
from pathlib import Path

import pytest

import reader
from checker import check

RECEIPT_DIR = Path(os.environ.get("RECEIPT_DIR", "images"))
EXPECTED = json.loads((RECEIPT_DIR / "expected.json").read_text())
IMAGES = sorted(EXPECTED)

pytestmark = pytest.mark.model


def server_is_up():
    if "openrouter" in reader.BASE_URL and not os.environ.get("OPENROUTER_API_KEY"):
        return False
    try:
        urllib.request.urlopen(reader.BASE_URL.rstrip("/") + "/models", timeout=5)
        return True
    except OSError:  # URLError, connection refused, and timeouts are all OSErrors
        return False


@pytest.fixture(scope="session")
def readings():
    """Read each image once and cache the result, so the four checks don't call the model four times."""
    if not server_is_up():
        pytest.skip(f"model server at {reader.BASE_URL} is down")
    cache = {}

    def get(name):
        if name not in cache:
            try:
                cache[name] = reader.read_receipt(str(RECEIPT_DIR / name))
                receipt, usage = cache[name]
                print(f"\n[{name}] {reader.MODEL} tokens in {usage.get('prompt_tokens')} out {usage.get('completion_tokens')}")
                print(json.dumps(receipt))
            except reader.ReadError as e:
                cache[name] = e
                print(f"\n[{name}] {reader.MODEL} failed read: {e}")
        result = cache[name]
        if isinstance(result, reader.ReadError):
            pytest.fail(f"failed read: {result}")
        return result[0]

    return get


def simple(name):
    return re.sub(r"[^a-z0-9 ]", "", name.lower()).strip()


@pytest.mark.parametrize("name", IMAGES)
def test_total(readings, name):
    got, want = readings(name)["total"], EXPECTED[name]["total"]
    assert abs(got - want) <= 0.01, f"total: model read {got}, key says {want}"


@pytest.mark.parametrize("name", IMAGES)
def test_item_count(readings, name):
    got, want = len(readings(name)["items"]), EXPECTED[name]["items"]
    assert got == want, f"items: model read {got}, key says {want}"


@pytest.mark.parametrize("name", IMAGES)
def test_merchant(readings, name):
    got, want = readings(name)["merchant"], EXPECTED[name]["merchant"]
    assert simple(got) == simple(want), f"merchant: model read {got!r}, key says {want!r}"


@pytest.mark.parametrize("name", IMAGES)
def test_date(readings, name):
    got, want = readings(name)["date"], EXPECTED[name]["date"]
    assert got == want, f"date: model read {got!r}, key says {want!r}"


@pytest.mark.parametrize("name", IMAGES)
def test_no_problems(readings, name):
    problems = check(readings(name))
    assert problems == [], "checker: " + "; ".join(problems)
