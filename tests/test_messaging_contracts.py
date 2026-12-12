"""Official wire shapes with fake identities; no provider sandbox or network."""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json

import httpx
import pytest

from app.integrations.messaging.client import ProviderClient
from app.integrations.messaging.contracts import ProviderError
from app.integrations.messaging.webhooks import parse, verify, strict_json

TOKEN = "10001:" + "A" * 35


def messenger(message=None):
    return {"object": "page", "entry": [{"id": "10001", "messaging": [{"sender": {"id": "20002"},
        "recipient": {"id": "10001"}, "timestamp": 1700000000000,
        "message": message or {"mid": "mid.$opaque/+==", "text": "Synthetic question"}}]}]}


def telegram(**message):
    return {"update_id": 100, "message": {"message_id": 9, "date": 1700000000,
        "chat": {"id": 20002, "type": "private"}, "from": {"id": 20002, "is_bot": False}, "text": "Synthetic", **message}}


@pytest.mark.parametrize("mutation", ["missing", "wrong", "different-body", "uppercase", "short"])
def test_meta_signature_authenticates_exact_raw_bytes(mutation):
    raw = json.dumps(messenger()).encode()
    signature = "sha256=" + hmac.new(b"fake-secret", raw, hashlib.sha256).hexdigest()
    verify("messenger", raw, {"x-hub-signature-256": signature}, {"app_secret": "fake-secret"})
    if mutation == "missing":
        signature = ""
    elif mutation == "wrong":
        signature = "sha256=" + "0" * 64
    elif mutation == "different-body":
        raw += b" "
    elif mutation == "uppercase":
        signature = signature.upper()
    else:
        signature = signature[:-1]
    with pytest.raises(ProviderError, match="invalid_signature"):
        verify("messenger", raw, {"x-hub-signature-256": signature}, {"app_secret": "fake-secret"})


def test_telegram_secret_header_is_distinct_from_the_bot_token():
    secret = "s" * 40
    verify("telegram", b"{}", {"x-telegram-bot-api-secret-token": secret}, {"webhook_secret": secret})
    for supplied in [TOKEN, "", "s" * 39]:
        with pytest.raises(ProviderError):
            verify("telegram", b"{}", {"x-telegram-bot-api-secret-token": supplied}, {"webhook_secret": secret})


@pytest.mark.parametrize("raw", [b'{"a":1,"a":2}', b'[]', b'{"a":NaN}', b'{', b'{}'*140000],
    ids=["duplicate-key", "array", "nonfinite", "truncated", "oversize"])
def test_noncanonical_or_unbounded_json_is_rejected(raw):
    with pytest.raises(ProviderError):
        strict_json(raw)


def test_meta_identities_are_verified_binding_relative_not_supplied_tenant():
    body = messenger()
    body["shop_id"] = "forged-tenant"
    events = parse("messenger", "10001", json.dumps(body).encode())
    assert len(events) == 1 and events[0].buyer_id == "20002" and events[0].account_id == "10001"
    assert events[0].message_id == "mid.$opaque/+=="
    body["entry"][0]["messaging"][0]["recipient"]["id"] = "99999"
    with pytest.raises(ProviderError, match="recipient_mismatch"):
        parse("messenger", "10001", json.dumps(body).encode())


def test_meta_echo_never_becomes_new_customer_input():
    assert parse("messenger", "10001", json.dumps(messenger({"mid": "echo", "text": "Already sent", "is_echo": True})).encode()) == []


def test_read_watermark_does_not_invent_a_message_id_or_delivery():
    body = messenger()
    item = body["entry"][0]["messaging"][0]
    item.pop("message")
    item["read"] = {"watermark": 1700000000000}
    [event] = parse("messenger", "10001", json.dumps(body).encode())
    assert event.kind == "read" and event.message_id is None


def test_telegram_edits_are_control_events_not_new_generation_input():
    body = telegram(text="Edited synthetic")
    body["edited_message"] = body.pop("message")
    body["edited_message"]["edit_date"] = 1700000001
    [event] = parse("telegram", "10001", json.dumps(body).encode())
    assert event.kind == "edited" and event.sequence == 100 and event.message_id == "9"


def test_telegram_private_chat_buyer_must_match_sender():
    body = telegram(chat={"id": 30003, "type": "private"})
    with pytest.raises(ProviderError, match="recipient_mismatch"):
        parse("telegram", "10001", json.dumps(body).encode())
    body = telegram(chat={"id": -100, "type": "supergroup"})
    assert parse("telegram", "10001", json.dumps(body).encode()) == []


@pytest.mark.asyncio
async def test_live_send_is_disabled_before_any_http_request(monkeypatch):
    client = ProviderClient("telegram", "10001", {"access_token": TOKEN})
    async def forbidden(*args, **kwargs):
        raise AssertionError("No production transport may submit")
    monkeypatch.setattr(client, "request", forbidden)
    assert (await client.send_text("20002", "Synthetic")).kind == "disabled"


@pytest.mark.asyncio
@pytest.mark.parametrize("status,body,kind,code", [
    (200, {"ok": True, "result": {"message_id": 1, "chat": {"id": 20002}}}, "accepted", "provider_accepted"),
    (200, {"ok": True, "result": {"message_id": 1, "chat": {"id": 99999}}}, "ambiguous", "unverified_acknowledgment"),
    (200, {"ok": True}, "ambiguous", "unverified_acknowledgment"),
    (429, {"ok": False, "error_code": 429, "parameters": {"retry_after": 25}}, "rejected", "rate_limited"),
    (500, {"ok": False, "error_code": 500}, "ambiguous", "unverified_acknowledgment"),
    (401, {"ok": False, "error_code": 401, "description": "SECRET-MUST-NOT-ESCAPE"}, "rejected", "unauthorized"),
])
async def test_only_structured_proven_rejection_is_retryable(status, body, kind, code):
    def handle(request):
        assert request.url.host == "api.telegram.org"
        assert json.loads(request.content) == {"chat_id": "20002", "text": "Synthetic"}
        return httpx.Response(status, json=body)
    client = ProviderClient("telegram", "10001", {"access_token": TOKEN}, transport=httpx.MockTransport(handle))
    result = await client.send_text("20002", "Synthetic")
    assert (result.kind, result.code) == (kind, code)
    assert result.retryable is (status == 429)
    assert "SECRET" not in repr(result) and TOKEN not in repr(client)


@pytest.mark.asyncio
async def test_unknown_transport_outcome_never_becomes_safe_retry():
    def handle(request):
        raise httpx.ReadTimeout("SECRET-MUST-NOT-ESCAPE", request=request)
    client = ProviderClient("telegram", "10001", {"access_token": TOKEN}, transport=httpx.MockTransport(handle))
    result = await client.send_text("20002", "Synthetic")
    assert result.kind == "ambiguous" and not result.retryable and "SECRET" not in repr(result)


@pytest.mark.asyncio
async def test_meta_requires_standard_reply_window_and_validates_acceptance():
    calls = []
    def handle(request):
        calls.append(request)
        assert request.url.host == "graph.facebook.com" and request.url.path.endswith("/10001/messages")
        assert request.headers["authorization"] == "Bearer fake-page-token"
        return httpx.Response(200, json={"recipient_id": "20002", "message_id": "mid.accepted"})
    client = ProviderClient("messenger", "10001", {"access_token": "fake-page-token"}, transport=httpx.MockTransport(handle))
    old = datetime.now(timezone.utc) - timedelta(hours=25)
    assert (await client.send_text("20002", "Synthetic", last_inbound_at=old)).kind == "rejected"
    assert calls == []
    assert (await client.send_text("20002", "Synthetic", last_inbound_at=datetime.now(timezone.utc))).kind == "accepted"


@pytest.mark.asyncio
async def test_identity_proof_rejects_a_token_for_a_different_bot():
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json={"ok": True, "result": {"is_bot": True, "id": 99999}}))
    client = ProviderClient("telegram", "10001", {"access_token": TOKEN}, transport=transport)
    with pytest.raises(ProviderError, match="credentials_or_account_rejected"):
        await client.validate_credentials()


@pytest.mark.asyncio
@pytest.mark.parametrize('path,size', [('../secret', 5), ('/absolute', 5), ('photos//image.jpg', 5), ('https://attacker.invalid/file', 5), ('photos/a.jpg', 6_000_000), ('photos/a.jpg', True)])
async def test_telegram_file_paths_and_declared_sizes_fail_before_download(path, size):
    calls = []
    def respond(request):
        calls.append(request)
        return httpx.Response(200, json={'ok': True, 'result': {'file_path': path, 'file_size': size}})
    client = ProviderClient('telegram', '10001', {'access_token': TOKEN}, transport=httpx.MockTransport(respond))
    with pytest.raises(ProviderError, match='unsafe_attachment'):
        await client.telegram_file('fixture_file', limit=5_000_000)
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize('body', [{'ok':False,'error_code':429,'parameters':[]}, {'ok':True,'result':{'message_id':True,'chat':{'id':20002}}}])
async def test_malformed_structured_responses_never_raise_or_claim_acceptance(body):
    client = ProviderClient('telegram', '10001', {'access_token':TOKEN}, transport=httpx.MockTransport(lambda _:httpx.Response(429 if body.get('ok') is False else 200,json=body)))
    result = await client.send_text('20002', 'Synthetic')
    assert result.kind != 'accepted'


def test_bot_token_and_query_secrets_are_redacted_from_http_logs(caplog):
    import logging
    logger = logging.getLogger('httpx')
    with caplog.at_level(logging.INFO, logger='httpx'):
        logger.info('HTTP GET %s', 'https://api.telegram.org/bot'+TOKEN+'/getMe?access_token=SECRET-VALUE')
    assert TOKEN not in caplog.text and 'SECRET-VALUE' not in caplog.text and '[redacted]' in caplog.text


def test_ambiguous_telegram_update_and_cross_buyer_watermarks():
    body = telegram()
    body['edited_message'] = body['message']
    with pytest.raises(ProviderError, match='ambiguous_update'):
        parse('telegram','10001',json.dumps(body).encode())
    body = messenger()
    first = body['entry'][0]['messaging'][0]
    first.pop('message')
    first['read'] = {'watermark':first['timestamp']}
    event1 = parse('messenger','10001',json.dumps(body).encode())[0]
    first['sender']['id'] = '30003'
    event2 = parse('messenger','10001',json.dumps(body).encode())[0]
    assert event1.event_id != event2.event_id


@pytest.mark.asyncio
async def test_slow_webhook_and_credential_bodies_fail_with_bounded_errors():
    from types import SimpleNamespace
    from fastapi import HTTPException
    from app.api.v1.messaging_webhooks import raw_body
    from app.api.v1.channels import body
    from app.services.channels import ChannelCreate
    async def stream():
        yield b'{'
        raise TimeoutError('synthetic slow transport')
    request = SimpleNamespace(stream=stream)
    for operation in (lambda:raw_body(request), lambda:body(request,ChannelCreate)):
        with pytest.raises(HTTPException) as error:
            await operation()
        assert error.value.status_code == 408
