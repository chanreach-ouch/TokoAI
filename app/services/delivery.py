"""Provider contract boundary. Production delivery is intentionally disabled.

An adapter may declare rejection only when it proves no submission occurred.
HTTP 200, a timeout or a lost connection alone never proves acceptance/rejection.
No enabled/live adapter or configuration escape hatch exists in this batch.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class DeliveryResult:
    kind: str  # accepted, rejected, ambiguous, disabled
    code: str
    provider_message_id: str | None = None
    retryable: bool = False
    retry_after: float = 0

    def validated(self):
        if self.kind == "accepted" and isinstance(self.provider_message_id, str) and self.provider_message_id.strip() and len(self.provider_message_id) <= 256:
            return DeliveryResult("accepted", "provider_accepted", self.provider_message_id)
        if self.kind == "rejected" and self.code in {"rate_limited", "temporarily_unavailable", "invalid_recipient", "unauthorized", "forbidden", "invalid_request"}:
            return DeliveryResult("rejected", self.code, retryable=self.retryable is True and self.code in {"rate_limited", "temporarily_unavailable"}, retry_after=self.retry_after)
        if self.kind == "disabled":
            return DeliveryResult("disabled", "provider_disabled")
        return DeliveryResult("ambiguous", "unverified_acknowledgment")


class DisabledAdapter:
    async def send(self, *, shop_id, channel, recipient_id, text, command_id):
        return DeliveryResult("disabled", "provider_disabled")
