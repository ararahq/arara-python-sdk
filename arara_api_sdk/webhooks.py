"""Verification of the webhooks Arara sends to your server."""

import hashlib
import hmac
import time
from typing import Optional, Union

DEFAULT_TOLERANCE_SECONDS = 300


def verify_webhook_signature(
    payload: Union[bytes, str],
    signature: Optional[str],
    timestamp: Optional[str],
    secret: str,
    tolerance_seconds: Optional[int] = DEFAULT_TOLERANCE_SECONDS,
    now: Optional[float] = None,
) -> bool:
    """Tell whether a webhook delivery was signed with your secret.

    Args:
        payload: The raw request body, before any JSON parsing.
        signature: The ``X-Arara-Signature`` header (``sha256=<hex>``).
        timestamp: The ``X-Arara-Timestamp`` header (unix seconds).
        secret: The webhook secret as shown in the panel (``whsec_...``).
        tolerance_seconds: Maximum clock difference accepted; None disables it.
        now: Current unix time, for tests.

    Returns:
        True when the signature matches and the delivery is recent.

    """
    if not secret or not signature or not timestamp:
        return False
    try:
        sent_at = int(timestamp)
    except ValueError:
        return False
    if tolerance_seconds is not None:
        current = time.time() if now is None else now
        if abs(current - sent_at) > tolerance_seconds:
            return False
    body = payload.encode() if isinstance(payload, str) else payload
    digest = hmac.new(
        secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={digest}".encode(), signature.encode())
