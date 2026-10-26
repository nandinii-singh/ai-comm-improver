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
import os
import re
import secrets
import zlib

import httpx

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


# ---------------------------------------------------------------------------
# Optional short links (server-side storage)
# ---------------------------------------------------------------------------
# If UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN are set (free tier at
# upstash.com), results are stored there and the link only carries a short ID:
#     https://<app>/?s=Ab3dE9xQ
# If they are not set, or storage fails, the app falls back to the long
# self-contained links above, so sharing always works.

SHORT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,12}$")
SHORT_LINK_TTL_DAYS = int(os.environ.get("SHARE_TTL_DAYS", "180"))


def _secret(name: str) -> str:
    """Read a setting from environment variables, then Streamlit secrets."""
    value = os.environ.get(name, "").strip()
    if value:
        return value
    try:
        import streamlit as st

        return str(st.secrets.get(name, "")).strip()
    except Exception:
        return ""


def _store():
    url = _secret("UPSTASH_REDIS_REST_URL").rstrip("/")
    token = _secret("UPSTASH_REDIS_REST_TOKEN")
    return (url, token) if url and token else None


# Human-readable reason for the most recent storage failure (shown in the UI
# so setup problems aren't silent).
last_error = ""


def short_links_enabled() -> bool:
    return _store() is not None


def _command(*args):
    """Run one Redis command through Upstash's REST API; None on any failure."""
    global last_error
    store = _store()
    if not store:
        last_error = "Upstash secrets not found"
        return None
    url, token = store
    try:
        resp = httpx.post(
            url,
            headers={"Authorization": f"Bearer {token}"},
            json=list(args),
            timeout=5.0,
        )
        data = resp.json()
        if resp.status_code != 200 or "error" in data:
            last_error = f"Upstash replied {resp.status_code}: {data.get('error', 'unknown error')}"
            return None
        last_error = ""
        return data.get("result")
    except Exception as e:
        last_error = f"Could not reach Upstash ({type(e).__name__}: {e})"
        return None


def save_short(token: str):
    """Store a share token and return a short ID, or None if storage isn't available."""
    if not short_links_enabled():
        return None
    ttl = SHORT_LINK_TTL_DAYS * 86400
    for _ in range(3):  # retry on the (very unlikely) ID collision
        short_id = secrets.token_urlsafe(6)  # 8 URL-safe characters
        if _command("SET", f"share:{short_id}", token, "EX", ttl, "NX") == "OK":
            return short_id
    return None


def resolve_share(value):
    """
    Turn the ?s= value from a link into a shared result dict (or None).
    Accepts both short IDs and long self-contained tokens, so old links keep working.
    """
    if not value or not isinstance(value, str):
        return None
    if SHORT_ID_RE.match(value):
        stored = _command("GET", f"share:{value}")
        return decode_share(stored) if isinstance(stored, str) else None
    return decode_share(value)
