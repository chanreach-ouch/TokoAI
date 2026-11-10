"""Live TikTok delivery is disabled pending a verified provider contract.

All outbound requests must use the durable outbox. There is deliberately no
network code or runtime flag that can re-enable the previously assumed endpoint.
"""

async def send_message(recipient_id: str, text: str, shop_id: str):
    raise RuntimeError("Direct delivery disabled; use the transactional outbox")
