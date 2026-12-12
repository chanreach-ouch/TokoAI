import base64
import json
import os
import uuid

from pydantic import SecretStr
import pytest

from app.config import settings
from app.integrations.messaging.contracts import ProviderError
from app.services.channel_secrets import seal, unseal, storage_configured


@pytest.fixture
def vault(monkeypatch):
    ring = {name: base64.urlsafe_b64encode(os.urandom(32)).decode() for name in ("old", "new")}
    monkeypatch.setattr(settings, "MESSAGING_CREDENTIAL_KEYS", SecretStr(json.dumps(ring)))
    monkeypatch.setattr(settings, "MESSAGING_ACTIVE_KEY", "old")
    return ring


@pytest.mark.parametrize("changed", ["shop_id", "object_id", "provider", "purpose", "ciphertext"])
def test_encrypted_secrets_are_bound_to_exact_tenant_object_and_purpose(vault, changed):
    scope = {"shop_id": uuid.uuid4(), "object_id": uuid.uuid4(), "provider": "telegram", "purpose": "credentials"}
    encrypted = seal({"access_token": "synthetic-secret-value"}, **scope)
    assert "synthetic-secret-value" not in encrypted
    assert unseal(encrypted, **scope)["access_token"] == "synthetic-secret-value"
    if changed == "ciphertext":
        encrypted = encrypted[:-5] + "AAAAA"
    else:
        scope[changed] = str(uuid.uuid4())
    with pytest.raises(ProviderError) as error:
        unseal(encrypted, **scope)
    assert str(error.value) == "credential_unavailable"


def test_key_rotation_can_decrypt_retained_old_envelopes(vault, monkeypatch):
    scope = {"shop_id": uuid.uuid4(), "object_id": uuid.uuid4(), "provider": "messenger"}
    old = seal({"access_token": "synthetic"}, **scope)
    monkeypatch.setattr(settings, "MESSAGING_ACTIVE_KEY", "new")
    new = seal({"access_token": "synthetic"}, **scope)
    assert old != new and unseal(old, **scope) == unseal(new, **scope)
    assert ":old:" in old and ":new:" in new


def test_missing_key_ring_never_falls_back_to_jwt_secret(monkeypatch):
    monkeypatch.setattr(settings, "MESSAGING_CREDENTIAL_KEYS", None)
    assert not storage_configured()
    with pytest.raises(ProviderError, match="credential_storage_unavailable"):
        seal({}, shop_id=uuid.uuid4(), object_id=uuid.uuid4(), provider="telegram")
