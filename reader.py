import base64
import json
import os
import sys
import urllib.error
import urllib.request

from checker import check

BASE_URL = os.environ.get("CHAT_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("CHAT_MODEL", "gemma3:4b")
NUMBER_FIELDS = ("subtotal", "discount", "tax", "total")
REQUIRED = ("merchant", "date", "items", "subtotal", "total")

PROMPT = """Read this receipt. Answer only with a JSON object with these fields:
"merchant": the store name as printed,
"date": "YYYY-MM-DD", or null if the year is not printed,
"items": a list of {"name", "quantity", "unit_price"} for each purchased item,
"subtotal", "discount", "tax", "total": numbers.
The discount is a positive number (0 if there is none). Copy the numbers exactly as printed; do not correct them."""


class ReadError(Exception):
    pass


def to_number(value, field):
    """Accept a number, or a plain numeric string like "13.66". Anything else is a failed read."""
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            pass
    raise ReadError(f"field {field!r} is not a number: {value!r}")


def parse_reply(text):
    """Take the outermost {...} out of the model's reply and check its fields. Raises ReadError."""
    if not text or not text.strip():
        raise ReadError("empty reply")
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ReadError(f"reply is not JSON: {text[:200]!r}")
    try:
        receipt = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        raise ReadError(f"reply is not JSON: {text[:200]!r}")

    for field in REQUIRED:
        if field not in receipt:
            raise ReadError(f"missing field {field!r}")
    for field in NUMBER_FIELDS:
        if receipt.get(field) is not None:
            receipt[field] = to_number(receipt[field], field)
    if not isinstance(receipt["items"], list):
        raise ReadError("field 'items' is not a list")
    for item in receipt["items"]:
        item["quantity"] = to_number(item.get("quantity", 1), "quantity")
        item["unit_price"] = to_number(item.get("unit_price"), "unit_price")
    return receipt


def read_receipt(path):
    """Send one image to the vision model. Returns (receipt, usage)."""
    with open(path, "rb") as f:
        image = base64.b64encode(f.read()).decode()
    body = {
        "model": MODEL,
        "max_tokens": 1500,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": PROMPT},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image}"}},
        ]}],
    }
    headers = {"Content-Type": "application/json"}
    if os.environ.get("OPENROUTER_API_KEY") and "openrouter" in BASE_URL:
        headers["Authorization"] = f"Bearer {os.environ['OPENROUTER_API_KEY']}"
    request = urllib.request.Request(BASE_URL.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        raise ReadError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
    except (urllib.error.URLError, TimeoutError) as e:
        raise ReadError(f"could not reach the model server at {BASE_URL}: {e}")
    usage = data.get("usage", {})
    return parse_reply(data["choices"][0]["message"].get("content")), usage


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 reader.py path/to/receipt.png")
    try:
        receipt, usage = read_receipt(sys.argv[1])
    except ReadError as e:
        sys.exit(f"Failed read: {e}")
    print(json.dumps(receipt, indent=2))
    problems = check(receipt)
    print("\n".join(f"PROBLEM: {p}" for p in problems) or "No problems: the numbers add up.")
    print(f"Model: {MODEL} | Input tokens: {usage.get('prompt_tokens')} | Output tokens: {usage.get('completion_tokens')}")
