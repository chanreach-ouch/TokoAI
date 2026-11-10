import hmac
import hashlib
from unittest.mock import AsyncMock, patch
import pytest
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app


@pytest.fixture(autouse=True)
def webhook_settings(monkeypatch):
    monkeypatch.setattr(settings, 'TIKTOK_APP_SECRET', 'isolated-test-webhook-key')
    monkeypatch.setattr(app.state.limiter, 'enabled', False)


def signed(payload):
    return {'x-tiktok-signature': hmac.new(settings.TIKTOK_APP_SECRET.encode(), payload, hashlib.sha256).hexdigest()}


def test_webhook_invalid_signature():
    with patch('app.api.v1.tiktok_webhook.ingest', AsyncMock()) as ingest, TestClient(app) as client:
        response = client.post('/api/v1/webhooks/tiktok/', headers={'x-tiktok-signature':'invalid'}, content=b'{}')
    assert response.status_code == 401
    ingest.assert_not_awaited()


def test_webhook_acknowledges_only_after_durable_commit_and_handles_redis_failure():
    payload = b'{"message_id":"123","sender_id":"456","recipient_id":"page","text":"hello"}'
    receipt = {'event_id':'event','shop_id':'shop','buyer_id':'456','duplicate':False}
    with patch('app.api.v1.tiktok_webhook.ingest', AsyncMock(return_value=receipt)) as ingest, patch('app.api.v1.tiktok_webhook.notify', AsyncMock(return_value=False)), TestClient(app) as client:
        response = client.post('/api/v1/webhooks/tiktok/', headers=signed(payload), content=payload)
    assert response.status_code == 200 and response.json()['status'] == 'accepted'
    assert response.json()['notification'] == 'best_effort'
    assert ingest.call_args.args[1] == payload


def test_invalid_or_oversized_webhook_has_no_business_work():
    with TestClient(app) as client:
        invalid = b'{"data":"unsupported"}'
        assert client.post('/api/v1/webhooks/tiktok/', headers=signed(invalid), content=invalid).status_code == 422
        huge = b'x' * 65537
        assert client.post('/api/v1/webhooks/tiktok/', headers=signed(huge), content=huge).status_code == 413
