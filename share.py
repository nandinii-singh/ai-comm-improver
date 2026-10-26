"""
Share-by-link helpers for the AI Technical Communication Improver.

How it works
------------
Streamlit apps have no database of their own, so instead of storing results
on a server we pack the whole result (question, answer and feedback) into
the link itself:

    result dict -> JSON -> zlib-compress -> URL-safe base64 -> "?s=<token>"

When someone opens a link with ``?s=<token>``, the app decodes the token and
shows the same result in a read-only view. Nothing is stored anywhere, so
links never expire and no extra setup (database, storage, API key) is needed.

Because the data lives inside the link, anyone who has the link can read it.
Decoding is defensive: tokens come from the URL, so they are treated as
untrusted input (size-limited, type-checked, and length-capped).
"""

import base64
import json
import zlib

# Longest token we'll try to decode (guards against absurdly long URLs).
MAX_TOKEN_LEN = 20_000
# Longest token we'll *create*. Beyond this, links get unreliable in
# browsers, WhatsApp and email clients, so the UI tells the user instead.
MAX_SHARE_TOKEN_LEN = 7_000
# Cap on decompressed size (guards against zip-bomb style tokens).
MAX_JSON_BYTES = 100_000
# Cap per text field after decoding.
MAX_TEXT_LEN = 6_000

_TEXT_FIELDS = ("improved_version", "clarity_feedback", "interviewer_feedback")
_LIST_FIELDS = ("wording_suggestions", "follow_up_questions")
_BREAKDOWN_FIELDS = ("structure", "clarity", "completeness", "professional_tone")


def _text(value) -> str:
    return str(value)[:MAX_TEXT_LEN] if value is not None else ""


def _int(value, default=0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def clean_result(result) -> dict:
    """Rebuild a result dict containing only the expected keys and types."""
    if not isinstance(result, dict):
        result = {}

    cleaned = {
        "communication_score": max(0, min(100, _int(result.get("communication_score")))),
    }
    for key in _TEXT_FIELDS:
        cleaned[key] = _text(result.get(key))
    for key in _LIST_FIELDS:
        items = result.get(key)
        items = items if isinstance(items, list) else []
        cleaned[key] = [_text(i) for i in items[:10]]

    breakdown = result.get("score_breakdown")
    breakdown = breakdown if isinstance(breakdown, dict) else {}
    cleaned["score_breakdown"] = {
        k: _int(breakdown[k], 0) for k in _BREAKDOWN_FIELDS if k in breakdown
    }
    return cleaned


def encode_share(question: str, answer: str, result: dict) -> str:
    """Pack a question, answer and result into a URL-safe token."""
    payload = {"q": question or "", "a": answer or "", "r": clean_result(result)}
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    packed = zlib.compress(raw, 9)
    return base64.urlsafe_b64encode(packed).decode("ascii").rstrip("=")


def decode_share(token):
    """
    Decode a token from encode_share().

    Returns a dict ``{"question": str, "answer": str, "result": dict}`` or
    ``None`` if the token is missing, damaged, or not one of ours.
    """
    if not token or not isinstance(token, str) or len(token) > MAX_TOKEN_LEN:
        return None
    try:
        padded = token + "=" * (-len(token) % 4)
        packed = base64.urlsafe_b64decode(padded.encode("ascii"))

        decompressor = zlib.decompressobj()
        raw = decompressor.decompress(packed, MAX_JSON_BYTES)
        if decompressor.unconsumed_tail:  # output would exceed the cap
            return None

        payload = json.loads(raw.decode("utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("r"), dict):
            return None

        return {
            "question": _text(payload.get("q")),
            "answer": _text(payload.get("a")),
            "result": clean_result(payload["r"]),
        }
    except Exception:
        return None
