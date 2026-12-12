"""Read-only workflow facts; writes still go through existing trusted services."""

import re
from sqlalchemy import select
from app.models import Order, User, FAQ
from sqlalchemy import func


async def saved_faq(session, owner_id, query):
    """Exact saved answers are quoted shop information, never tool authority."""
    if query.intent not in {"unknown", "discovery", "shipping", "hours", "returns"}:
        return None
    rows = (
        (
            await session.execute(
                select(FAQ)
                .where(
                    FAQ.seller_id == owner_id,
                    func.lower(func.normalize(FAQ.question)) == query.normalized,
                )
                .limit(2)
            )
        )
        .scalars()
        .all()
    )
    if len(rows) != 1 or not rows[0].answer.strip():
        return None
    from app.agent.grounding import safe_label
    import json

    label = "Shop’s saved answer" if query.language == "en" else "ចម្លើយដែលហាងបានកត់ត្រា"
    return f"{label}: {json.dumps(safe_label(rows[0].answer, 500), ensure_ascii=False)}"


async def order_status(session, shop_id, channel, buyer_id, text, language):
    number = re.search(r"(?:order|កម្ម៉ង់)\s*#?\s*(\d{1,12})", text, re.IGNORECASE)
    statement = (
        select(Order)
        .join(User, User.id == Order.user_id)
        .where(
            Order.shop_id == shop_id,
            User.shop_id == shop_id,
            User.channel == channel,
            User.tiktok_open_id == buyer_id,
        )
    )
    if number:
        statement = statement.where(Order.id == int(number[1]))
    rows = (
        (
            await session.execute(
                statement.order_by(Order.created_at.desc(), Order.id.desc()).limit(3)
            )
        )
        .scalars()
        .all()
    )
    if not rows:
        return (
            "No matching order for this shop and conversation. Please confirm the order number with the owner."
            if language == "en"
            else "មិនឃើញកម្ម៉ង់ដែលត្រូវនឹងហាង និងអតិថិជននេះទេបង។ សូមបញ្ជាក់លេខកម្ម៉ង់ជាមួយម្ចាស់ហាងសិនណា។"
        )
    values = []
    for row in rows:
        state = row.order_state or "LEGACY_UNKNOWN"
        if not re.fullmatch(r"[A-Z_]{1,32}", state):
            state = "LEGACY_UNKNOWN"
        values.append(f"#{row.id}: {state}")
    return (
        ("Recorded order state: " if language == "en" else "ស្ថានភាពកម្ម៉ង់ដែលបានកត់ត្រា៖ ")
        + ", ".join(values)
        + (
            ". Payment and delivery need their own verified records."
            if language == "en"
            else "។ ការបង់ប្រាក់ និងការដឹកដល់ត្រូវការកំណត់ត្រាផ្ទៀងផ្ទាត់ដោយឡែក។"
        )
    )
