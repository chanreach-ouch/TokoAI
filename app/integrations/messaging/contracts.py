"""Provider-specific facts shared by ingress, the durable ledger and channel UI."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

CHANNELS = ("tiktok", "messenger", "instagram", "telegram")
Provider = Literal["tiktok", "messenger", "instagram", "telegram"]


class ProviderError(ValueError):
    """Only stable, non-secret error codes may leave an adapter."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class NormalizedEvent:
    account_id: str
    buyer_id: str
    event_id: str
    kind: Literal["message", "edited", "deleted", "delivery", "read", "handoff"]
    occurred_at: datetime
    text: str = ""
    message_id: str | None = None
    sequence: int | None = None
    attachments: tuple[dict, ...] = field(default_factory=tuple)


CAPABILITIES = {
    "tiktok": {"name": "TikTok", "contract": "restricted_product_contract_required", "text": False,
        "images": False, "delivery_receipts": False, "read_receipts": False, "edits": False,
        "max_text": 0, "setup": "Merchant messaging product, entitlement and captured sandbox contract required."},
    "messenger": {"name": "Facebook Messenger", "contract": "documented", "text": True,
        "images": True, "delivery_receipts": True, "read_receipts": True, "edits": True,
        "max_text": 2000, "setup": "Page messaging task, pages_messaging/pages_manage_metadata and app review; standard 24-hour replies only."},
    "instagram": {"name": "Instagram", "contract": "documented", "text": True,
        "images": True, "delivery_receipts": False, "read_receipts": True, "edits": True,
        "max_text": 1000, "setup": "Instagram Login professional account, instagram_business_manage_messages, reviewed access and conversation routing."},
    "telegram": {"name": "Telegram (optional)", "contract": "documented", "text": True,
        "images": True, "delivery_receipts": False, "read_receipts": False, "edits": True,
        "max_text": 4096, "setup": "Bot owner token, getMe identity check and a distinct webhook secret; private chats only."},
}
