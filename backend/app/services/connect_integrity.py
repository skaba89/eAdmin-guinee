"""Canonical signing primitives; not a transport or replay protection layer."""

import hashlib
import hmac
import json

from app.services.connect_contract import ConnectEvent


def sign_event(event: ConnectEvent, key: bytes) -> str:
    if not isinstance(key, bytes) or len(key) < 32:
        raise ValueError("Signing key must contain at least 32 bytes")
    payload = json.dumps(
        event.as_envelope(), sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hmac.new(key, payload, hashlib.sha256).hexdigest()


def verify_event(event: ConnectEvent, key: bytes, signature: str) -> bool:
    if not isinstance(signature, str) or len(signature) != 64:
        return False
    if any(char not in "0123456789abcdef" for char in signature):
        return False
    return hmac.compare_digest(sign_event(event, key), signature)
