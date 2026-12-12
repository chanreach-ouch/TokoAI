"""Async documented API contracts. Live submission remains unconditionally off.

Only explicit MockTransport submissions can exercise formatting/reconciliation.
Credential validation performs no webhook registration or subscription calls.
"""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import math
import re
import logging

import httpx

from app.integrations.messaging.contracts import CAPABILITIES, ProviderError
from app.services.delivery import DeliveryResult

GRAPH_VERSION = "v27.0"
MAX_JSON = 65536


class ProviderURLRedaction(logging.Filter):
    def filter(self, record):
        value = record.getMessage()
        value = re.sub(r"(bot[0-9]+)(?::|%3[Aa])[A-Za-z0-9_-]+", r"\1:[redacted]", value)
        value = re.sub(r"(?i)(access_token|client_secret|appsecret_proof|code)=[^&\s\"]+", r"\1=[redacted]", value)
        record.msg, record.args = value, ()
        return True


for logger_name in ("httpx", "httpcore.http11", "httpcore.http2", "httpcore.connection"):
    logging.getLogger(logger_name).addFilter(ProviderURLRedaction())


def retry_delay(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0
    return min(3600, max(0, number)) if math.isfinite(number) else 0


class ProviderClient:
    def __init__(self, provider, account_id, credentials, *, transport=None):
        if provider not in CAPABILITIES or not re.fullmatch(r"[0-9]{1,32}", account_id):
            raise ProviderError("invalid_account")
        self.provider, self.account_id = provider, account_id
        self._credentials, self._transport = credentials, transport

    def __repr__(self):
        return f"ProviderClient(provider={self.provider!r})"

    def endpoint(self, method):
        token = self._credentials.get("access_token", "")
        if self.provider == "telegram":
            if not re.fullmatch(r"[0-9]{1,32}:[A-Za-z0-9_-]{30,128}", token):
                raise ProviderError("invalid_credentials")
            return f"https://api.telegram.org/bot{token}/{method}", {"Accept-Encoding": "identity"}
        if self.provider not in {"messenger", "instagram"}:
            raise ProviderError("provider_contract_required")
        if not token or len(token) > 4096 or any(c in token for c in "\r\n\x00"):
            raise ProviderError("invalid_credentials")
        host = "graph.facebook.com" if self.provider == "messenger" else "graph.instagram.com"
        return f"https://{host}/{GRAPH_VERSION}/{method}", {"Authorization": "Bearer " + token, "Accept-Encoding": "identity"}

    async def request(self, method, *, data=None, query=None):
        url, headers = self.endpoint(method)
        try:
            async with httpx.AsyncClient(transport=self._transport, trust_env=False,
                    timeout=httpx.Timeout(8, connect=3), follow_redirects=False) as client:
                async with client.stream("POST" if data is not None else "GET", url, headers=headers, json=data, params=query) as response:
                    if response.headers.get("content-encoding", "identity").lower() != "identity":
                        raise ProviderError("invalid_provider_response")
                    raw = bytearray()
                    async for part in response.aiter_bytes(chunk_size=8192):
                        raw.extend(part)
                        if len(raw) > MAX_JSON:
                            raise ProviderError("invalid_provider_response")
                    # Keep provider body/description/URLs out of all exceptions.
                    import json
                    try:
                        body = json.loads(raw)
                    except (ValueError, UnicodeError, RecursionError):
                        raise ProviderError("invalid_provider_response") from None
                    if not isinstance(body, dict):
                        raise ProviderError("invalid_provider_response")
                    return response.status_code, body, retry_delay(response.headers.get("retry-after"))
        except (httpx.HTTPError, TimeoutError):
            raise ProviderError("transport_outcome_unknown") from None

    async def validate_credentials(self):
        if self.provider == "tiktok":
            raise ProviderError("provider_contract_required")
        if self.provider == "telegram":
            status, body, _ = await self.request("getMe")
            result = body.get("result")
            if status == 200 and body.get("ok") is True and isinstance(result, dict) and result.get("is_bot") is True and str(result.get("id")) == self.account_id:
                return {"account_id": self.account_id, "provider": self.provider}
        else:
            fields = "id" if self.provider == "messenger" else "user_id,username"
            query = {"fields": fields}
            secret = self._credentials.get("app_secret", "")
            if not secret:
                raise ProviderError("invalid_credentials")
            if self.provider == "messenger":
                query["appsecret_proof"] = hmac.new(secret.encode(), self._credentials["access_token"].encode(), hashlib.sha256).hexdigest()
            status, body, _ = await self.request("me", query=query)
            returned = body.get("id") if self.provider == "messenger" else body.get("user_id")
            if status == 200 and str(returned) == self.account_id:
                return {"account_id": self.account_id, "provider": self.provider}
        raise ProviderError("credentials_or_account_rejected")

    async def send_text(self, buyer_id, text, *, last_inbound_at=None):
        # The operator has not approved provider cutover. No setting/header/token
        # can turn a production transport into a live-send adapter.
        if not isinstance(self._transport, httpx.MockTransport):
            return DeliveryResult("disabled", "provider_disabled")
        limit = CAPABILITIES[self.provider]["max_text"]
        if not isinstance(text, str) or not text.strip() or len(text.encode("utf-16-le")) // 2 > limit or not re.fullmatch(r"[0-9]{1,32}", buyer_id):
            return DeliveryResult("rejected", "invalid_request")
        if self.provider in {"messenger", "instagram"}:
            now = datetime.now(timezone.utc)
            # Deliberately do not infer extended advertising/human-agent windows.
            if not last_inbound_at or last_inbound_at.tzinfo is None or not now - timedelta(hours=24) < last_inbound_at <= now:
                return DeliveryResult("rejected", "forbidden")
            data = {"recipient": {"id": buyer_id}, "message": {"text": text}}
            if self.provider == "messenger":
                data["messaging_type"] = "RESPONSE"
            method = self.account_id + "/messages"
        elif self.provider == "telegram":
            method, data = "sendMessage", {"chat_id": buyer_id, "text": text}
        else:
            return DeliveryResult("disabled", "provider_disabled")
        try:
            status, body, delay = await self.request(method, data=data)
        except ProviderError:
            return DeliveryResult("ambiguous", "transport_outcome_unknown")
        if self.provider == "telegram":
            result = body.get("result")
            if status == 200 and body.get("ok") is True and isinstance(result, dict) and type(result.get("message_id")) is int and result["message_id"] > 0 and isinstance(result.get("chat"), dict) and str(result["chat"].get("id")) == buyer_id:
                return DeliveryResult("accepted", "provider_accepted", str(result["message_id"]))
            # Only the structured documented API rejection proves no acceptance.
            if body.get("ok") is False and type(body.get("error_code")) is int:
                code = body["error_code"]
                parameters = body.get("parameters")
                delay = retry_delay(parameters.get("retry_after")) if isinstance(parameters, dict) else 0
                if code == status == 429:
                    return DeliveryResult("rejected", "rate_limited", retryable=True, retry_after=delay)
                if code == status and code in {400, 401, 403}:
                    return DeliveryResult("rejected", {400: "invalid_request", 401: "unauthorized", 403: "forbidden"}[code])
        else:
            mid = body.get("message_id")
            if status == 200 and isinstance(mid, str) and 0 < len(mid) <= 256 and body.get("recipient_id") == buyer_id:
                return DeliveryResult("accepted", "provider_accepted", mid)
            error = body.get("error")
            if isinstance(error, dict) and type(error.get("code")) is int and 400 <= status < 500:
                code = error["code"]
                if code == 190:
                    return DeliveryResult("rejected", "unauthorized")
                if code in {10, 200, 551}:
                    return DeliveryResult("rejected", "forbidden")
                if code == 100:
                    return DeliveryResult("rejected", "invalid_request")
                if code in {4, 17, 32, 613}:
                    return DeliveryResult("rejected", "rate_limited", retryable=True, retry_after=delay)
        # Unknown 2xx, non-JSON/5xx, disconnects and timeouts cannot authorize retry.
        return DeliveryResult("ambiguous", "unverified_acknowledgment")

    async def telegram_file(self, file_id, *, limit):
        if self.provider != "telegram" or not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", file_id):
            raise ProviderError("unsupported_attachment")
        status, body, _ = await self.request("getFile", data={"file_id": file_id})
        result = body.get("result")
        if status != 200 or body.get("ok") is not True or not isinstance(result, dict):
            raise ProviderError("attachment_unavailable")
        path = result.get("file_path", "")
        size = result.get("file_size")
        if not isinstance(path, str) or not re.fullmatch(r"[A-Za-z0-9_./-]{1,512}", path) or any(p in {"", ".", ".."} for p in path.split("/")) or type(size) is not int or not 0 < size <= limit:
            raise ProviderError("unsafe_attachment")
        base, _ = self.endpoint("getFile")
        url = base.replace("/bot", "/file/bot", 1).removesuffix("getFile") + path
        try:
            async with httpx.AsyncClient(transport=self._transport, trust_env=False, timeout=8, follow_redirects=False) as client:
                async with client.stream("GET", url, headers={"Accept-Encoding": "identity"}) as response:
                    if response.status_code != 200:
                        raise ProviderError("attachment_unavailable")
                    if response.headers.get("content-encoding", "identity").lower() != "identity":
                        raise ProviderError("unsafe_attachment")
                    data = bytearray()
                    async for part in response.aiter_bytes(chunk_size=8192):
                        data.extend(part)
                        if len(data) > limit:
                            raise ProviderError("attachment_size")
                    if len(data) != size:
                        raise ProviderError("attachment_size")
                    return bytes(data), response.headers.get("content-type", "").split(";", 1)[0]
        except (httpx.HTTPError, TimeoutError):
            raise ProviderError("attachment_unavailable") from None
