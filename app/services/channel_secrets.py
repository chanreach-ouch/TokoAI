"""Versioned AES-GCM envelopes, bound to tenant/object/purpose; no JWT key reuse."""
import base64
import binascii
import json
import os
import re

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config import settings
from app.integrations.messaging.contracts import ProviderError


def keys():
    raw = settings.MESSAGING_CREDENTIAL_KEYS
    if not raw or len(raw.get_secret_value()) > 8192:
        raise ProviderError("credential_storage_unavailable")
    try:
        parsed = json.loads(raw.get_secret_value())
        if not isinstance(parsed, dict) or not 1 <= len(parsed) <= 10:
            raise ValueError()
        result = {}
        for name, value in parsed.items():
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", name) or not isinstance(value, str):
                raise ValueError()
            key = base64.b64decode(value, altchars=b"-_", validate=True)
            if len(key) != 32:
                raise ValueError()
            result[name] = key
        if settings.MESSAGING_ACTIVE_KEY not in result:
            raise ValueError()
        return result
    except (ValueError, TypeError, binascii.Error):
        raise ProviderError("credential_storage_unavailable") from None


def storage_configured():
    try:
        keys()
        return True
    except ProviderError:
        return False


def associated(shop_id, object_id, provider, purpose):
    return json.dumps(["tokoai-channel-v1", str(shop_id), str(object_id), provider, purpose], separators=(",", ":")).encode()


def seal(value, *, shop_id, object_id, provider, purpose="credentials"):
    ring = keys()
    kid = settings.MESSAGING_ACTIVE_KEY
    plain = json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()
    if len(plain) > 16384:
        raise ProviderError("credential_size")
    nonce = os.urandom(12)
    encrypted = AESGCM(ring[kid]).encrypt(nonce, plain, associated(shop_id, object_id, provider, purpose))
    return "v1:" + kid + ":" + base64.urlsafe_b64encode(nonce + encrypted).decode()


def unseal(envelope, *, shop_id, object_id, provider, purpose="credentials"):
    try:
        if not isinstance(envelope, str) or len(envelope) > 24000:
            raise ValueError()
        version, kid, encoded = envelope.split(":", 2)
        ring = keys()
        if version != "v1" or kid not in ring:
            raise ValueError()
        packed = base64.b64decode(encoded, altchars=b"-_", validate=True)
        plain = AESGCM(ring[kid]).decrypt(packed[:12], packed[12:], associated(shop_id, object_id, provider, purpose))
        value = json.loads(plain)
        if not isinstance(value, dict):
            raise ValueError()
        return value
    except Exception:
        raise ProviderError("credential_unavailable") from None
