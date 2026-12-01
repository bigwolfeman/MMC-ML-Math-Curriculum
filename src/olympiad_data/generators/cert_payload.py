"""Shared out-of-band certification payload codec.

Generators attach a machine-readable certification payload to
``Problem.cert_payload`` so oracles can independently recompute the answer from
structured inputs instead of scraping the (human-facing, prose-guarded) trace.
The payload NEVER appears in the trace itself (per the trace-grammar contract:
"cert_payload on generators/base.Problem for machine payloads, never b64 in
trace").

This module centralises the encode/decode that ~7 generator/oracle pairs had
independently duplicated (boolean_logic, discrete_structures, calculus,
abstract_algebra, …). New code should import from here; the older duplicates are
left in place for their owning agents to converge.
"""

from __future__ import annotations

import base64
import json
from typing import Any


def encode_cert_payload(data: dict[str, Any]) -> str:
    """Serialise ``data`` to the canonical ``b64:<urlsafe-base64 json>`` form.

    ``sort_keys`` + compact separators make the encoding byte-identical for
    equal inputs, so a determinism gate over generated problems is stable.
    """
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def decode_cert_payload(payload: str | None) -> dict[str, Any] | None:
    """Decode a payload produced by :func:`encode_cert_payload`.

    Returns ``None`` for a missing/blank/malformed payload (fail-closed: the
    caller then declines to certify rather than trusting garbage).
    """
    if not payload:
        return None
    text = payload.strip()
    try:
        if text.startswith("b64:"):
            text = base64.urlsafe_b64decode(text[4:].encode("ascii")).decode("utf-8")
        data = json.loads(text)
    except Exception:
        return None
    return data if isinstance(data, dict) else None
