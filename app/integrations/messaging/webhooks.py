"""Bounded wire parsing. No database, credential discovery, network or AI work."""
from datetime import datetime, timezone
import hashlib
import hmac
import json
import re

from app.integrations.messaging.contracts import NormalizedEvent, ProviderError

MAX_BODY = 262144
MAX_EVENTS = 100


def strict_json(raw: bytes):
    if not raw or len(raw) > MAX_BODY:
        raise ProviderError("payload_size")
    def pairs(values):
        result = {}
        for key, value in values:
            if key in result:
                raise ValueError("Duplicate key")
            result[key] = value
        return result
    try:
        value = json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (ValueError, RecursionError, UnicodeError) as error:
        raise ProviderError("invalid_json") from error
    if not isinstance(value, dict):
        raise ProviderError("invalid_payload")
    return value


def verify(provider, raw, headers, credentials):
    """Meta signs raw bytes; Telegram authenticates its configured secret header."""
    if provider in {"messenger", "instagram"}:
        signature = headers.get("x-hub-signature-256", "")
        secret = credentials.get("app_secret", "")
        if not secret or not re.fullmatch(r"sha256=[0-9a-f]{64}", signature):
            raise ProviderError("invalid_signature")
        expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise ProviderError("invalid_signature")
    elif provider == "telegram":
        secret = credentials.get("webhook_secret", "")
        supplied = headers.get("x-telegram-bot-api-secret-token", "")
        if not re.fullmatch(r"[A-Za-z0-9_-]{32,256}", secret) or not hmac.compare_digest(supplied, secret):
            raise ProviderError("invalid_signature")
    else:
        raise ProviderError("provider_contract_required")


def challenge(credentials, mode, token, value):
    expected = credentials.get("verify_token", "")
    if mode != "subscribe" or not expected or not isinstance(token, str) or not hmac.compare_digest(token, expected):
        raise ProviderError("invalid_verification_token")
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", value):
        raise ProviderError("invalid_challenge")
    return value


def identity(value):
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ProviderError("invalid_identity")
    value = str(value)
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,256}", value):
        raise ProviderError("invalid_identity")
    return value


def opaque_id(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 256 or any(ord(c) < 33 or ord(c) > 126 for c in value):
        raise ProviderError("invalid_message_id")
    return value


def timestamp(value, *, milliseconds=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ProviderError("invalid_timestamp")
    try:
        return datetime.fromtimestamp(value / (1000 if milliseconds else 1), timezone.utc)
    except (ValueError, OverflowError, OSError) as error:
        raise ProviderError("invalid_timestamp") from error


def bounded_text(value):
    if value is None:
        return ""
    if not isinstance(value, str) or len(value) > 8000 or "\x00" in value:
        raise ProviderError("invalid_text")
    return value


def event_key(kind, target, when):
    return kind + ":" + hashlib.sha256(json.dumps([target, when], sort_keys=True).encode()).hexdigest()


def parse(provider, account_id, raw):
    body = strict_json(raw)
    try:
        events = telegram(account_id, body) if provider == "telegram" else meta(provider, account_id, body)
    except (TypeError, KeyError, AttributeError) as error:
        raise ProviderError("invalid_payload") from error
    if len(events) > MAX_EVENTS:
        raise ProviderError("event_limit")
    return events


def telegram(account_id, body):
    update = body.get("update_id")
    if type(update) is not int or not 0 <= update < 2**63:
        raise ProviderError("invalid_update_id")
    if "message" in body and "edited_message" in body:
        raise ProviderError("ambiguous_update")
    message = body.get("message") or body.get("edited_message")
    if message is None:
        return []  # Membership/channel/business updates are not private customer DMs.
    if not isinstance(message, dict):
        raise ProviderError("invalid_payload")
    chat = message.get("chat", {})
    sender = message.get("from", {})
    if chat.get("type") != "private" or sender.get("is_bot") is not False:
        return []
    buyer = identity(sender.get("id"))
    if identity(chat.get("id")) != buyer:
        raise ProviderError("recipient_mismatch")
    mid = identity(message.get("message_id"))
    edited = "edited_message" in body
    when = timestamp(message.get("edit_date") if edited else message.get("date"))
    text = bounded_text(message.get("text") or message.get("caption"))
    attachments = []
    photos = message.get("photo", [])
    if not isinstance(photos, list) or len(photos) > 10:
        raise ProviderError("invalid_attachment")
    if photos:
        photo = photos[-1]
        attachments.append({"kind": "image", "file_id": identity(photo.get("file_id")),
            "size": photo.get("file_size"), "mime": "image/jpeg"})
    for field, kind in (("voice", "audio"), ("audio", "audio"), ("document", "file"), ("video", "video")):
        if field in message:
            item = message[field]
            attachments.append({"kind": kind, "file_id": identity(item.get("file_id")),
                "size": item.get("file_size"), "mime": item.get("mime_type")})
    if len(attachments) > 5:
        raise ProviderError("invalid_attachment")
    if not text and not attachments:
        return []
    return [NormalizedEvent(account_id, buyer, str(update), "edited" if edited else "message", when,
        text, mid, update, tuple(attachments))]


def meta(provider, account_id, body):
    if provider not in {"messenger", "instagram"}:
        raise ProviderError("provider_contract_required")
    if body.get("object") != ("page" if provider == "messenger" else "instagram"):
        raise ProviderError("wrong_product")
    entries = body.get("entry")
    if not isinstance(entries, list) or not 1 <= len(entries) <= MAX_EVENTS:
        raise ProviderError("invalid_batch")
    result = []
    for entry in entries:
        if identity(entry.get("id")) != account_id:
            raise ProviderError("recipient_mismatch")
        messages = entry.get("messaging", [])
        if not isinstance(messages, list) or len(messages) > MAX_EVENTS:
            raise ProviderError("invalid_batch")
        for event in messages:
            msg = event.get("message")
            if isinstance(msg, dict) and (msg.get("is_echo") is True or msg.get("is_self") is True):
                continue
            if identity(event.get("recipient", {}).get("id")) != account_id:
                raise ProviderError("recipient_mismatch")
            buyer = identity(event.get("sender", {}).get("id"))
            if buyer == account_id:
                continue
            when_raw = event.get("timestamp")
            when = timestamp(when_raw, milliseconds=True)
            if isinstance(msg, dict):
                mid = opaque_id(msg.get("mid"))
                kind = "deleted" if msg.get("is_deleted") is True else "message"
                if msg.get("admin_text") and msg.get("handoff_reason"):
                    kind = "handoff"
                attachments = []
                raw_attachments = msg.get("attachments", [])
                if not isinstance(raw_attachments, list) or len(raw_attachments) > 5:
                    raise ProviderError("invalid_attachment")
                for attachment in raw_attachments:
                    url = attachment.get("payload", {}).get("url")
                    if not isinstance(url, str) or not 1 <= len(url) <= 4096:
                        raise ProviderError("invalid_attachment")
                    attachments.append({"kind": attachment.get("type", "unsupported"), "url": url})
                text = bounded_text(msg.get("text"))
                if kind == "message" and not text and not attachments:
                    continue
                result.append(NormalizedEvent(account_id, buyer, mid if kind == "message" else event_key(kind, mid, when_raw),
                    kind, when, text, mid, attachments=tuple(attachments)))
            elif isinstance(event.get("message_edit"), dict):
                edited = event["message_edit"]
                mid = opaque_id(edited.get("mid"))
                number = edited.get("num_edit")
                if number is not None and (type(number) is not int or not 0 < number < 2**31):
                    raise ProviderError("invalid_edit_sequence")
                result.append(NormalizedEvent(account_id, buyer, event_key("edited", [mid, number], when_raw),
                    "edited", when, bounded_text(edited.get("text")), mid, sequence=number))
            elif isinstance(event.get("delivery"), dict) and provider == "messenger":
                mids = event["delivery"].get("mids", [])
                if not isinstance(mids, list) or len(mids) > MAX_EVENTS:
                    raise ProviderError("invalid_receipt")
                for mid in mids:
                    mid = opaque_id(mid)
                    result.append(NormalizedEvent(account_id, buyer, event_key("delivery", mid, when_raw), "delivery", when, message_id=mid))
            elif isinstance(event.get("read"), dict):
                # A watermark has no safe per-message mapping to local enqueue time.
                # Retain it as an unmapped receipt, never infer delivery from it.
                mid = event["read"].get("mid")
                target = opaque_id(mid) if mid is not None else None
                result.append(NormalizedEvent(account_id, buyer, event_key("read", [buyer, target or event["read"]], when_raw),
                    "read", when, message_id=target))
            if len(result) > MAX_EVENTS:
                raise ProviderError("event_limit")
    return result
