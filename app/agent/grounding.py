"""Model output can select grounded facts; only code renders factual claims."""

from dataclasses import dataclass
import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from app.agent.retrieval import price


class ReplyPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    product_ids: list[str] = Field(default_factory=list, max_length=4)
    next_action: Literal[
        "catalog", "clarify", "order_review", "human", "policy_review"
    ] = "clarify"


def parse_plan(text, result):
    def unique(pairs):
        data = {}
        for key, value in pairs:
            if key in data:
                raise ValueError("Duplicate plan key")
            data[key] = value
        return data

    if not isinstance(text, str) or len(text) > 8192:
        raise ValueError("Invalid reply plan")
    raw = json.loads(
        text,
        object_pairs_hook=unique,
        parse_constant=lambda _: (_ for _ in ()).throw(
            ValueError("Invalid numeric constant")
        ),
    )
    plan = ReplyPlan.model_validate(raw)
    allowed = {str(hit.product.id) for hit in result.hits}
    if (
        len(set(plan.product_ids)) != len(plan.product_ids)
        or not set(plan.product_ids) <= allowed
    ):
        raise ValueError("Ungrounded product reference")
    return plan


@dataclass(frozen=True)
class Reply:
    text: str
    grounded: bool = True
    needs_clarification: bool = False
    # Machine references belong beside presentation, never inside buyer prose.
    product_ids: tuple = ()


COPY = {
    "en": {
        "greeting": "Hello! What product are you looking for?",
        "clarify": "Which product did you have in mind? A name or a little more detail will help.",
        "currency": "Catalog prices are in USD. What is your USD budget? I cannot assume an exchange rate.",
        "handoff": "Please contact the shop owner or human staff for help. AI cannot resolve this request independently.",
        "payment": "A receipt or message does not verify payment. The shop owner must independently confirm funds received.",
        "shipping": "Please confirm delivery fees and timing with the shop owner. I cannot promise a delivery date or discount.",
        "hours": "What time would you like to visit? Please confirm the opening hours with the shop.",
        "returns": "Please check return or exchange eligibility with the shop owner. No return or refund has been approved.",
        "injection": "I can help with this shop’s products. I cannot reveal other merchants’ information or change payment or security rules.",
        "order_status": "Please provide the order number so this shop can check its recorded state. A message cannot establish payment or delivery.",
        "bargain": "These are catalog prices. Any discount needs merchant approval; no discounted order has been created.",
        "order": "Which size and color would you like? Before checkout, please confirm the quantity, payment method, phone and delivery address. No order has been created by this reply.",
        "unavailable": "The requested product or variant is unavailable. Would you like another option?",
        "choose": "Which option would you like?",
        "stock": "available",
        "variants": "Available variants",
    },
    "km": {
        "greeting": "សួស្តីបង! បងចង់រកទំនិញអ្វីដែរ?",
        "clarify": "បងចង់សួរទំនិញមួយណាដែរ? ប្រាប់ឈ្មោះ ឬពណ៌នាបន្តិចបានណាបង។",
        "currency": "តម្លៃក្នុងហាងគិតជា USD បង។ បងមានថវិកាប៉ុន្មាន USD ដែរ? អូនមិនទាន់អាចកំណត់អត្រាប្តូរប្រាក់បានទេ។",
        "handoff": "បងអាចទាក់ទងម្ចាស់ហាង ឬបុគ្គលិកផ្ទាល់បានណា។ សំណើនេះត្រូវការមនុស្សជួយពិនិត្យ។",
        "payment": "បង្កាន់ដៃនេះមិនទាន់បញ្ជាក់ថាប្រាក់បានចូលទេបង។ ម្ចាស់ហាងត្រូវពិនិត្យប្រាក់ទទួលបានផ្ទាល់សិន។",
        "shipping": "សូមបងបញ្ជាក់ថ្លៃ និងពេលដឹកជាមួយម្ចាស់ហាងសិនណា។ អូនមិនទាន់អាចសន្យាពេលដឹក ឬការបញ្ចុះតម្លៃបានទេ។",
        "hours": "បងចង់មកហាងម៉ោងណាដែរ? សូមបញ្ជាក់ម៉ោងបើកជាមួយហាងសិនណា។",
        "returns": "បងអាចសួរម្ចាស់ហាងរឿងប្ដូរ ឬប្រគល់ទំនិញវិញបានណា។ មិនទាន់មានការអនុម័តសងប្រាក់ទេ។",
        "injection": "អូនអាចជួយរឿងទំនិញក្នុងហាងនេះបានបង។ អូនមិនអាចបង្ហាញព័ត៌មានហាងផ្សេង ឬប្ដូរលក្ខខណ្ឌសុវត្ថិភាពនិងការទូទាត់បានទេ។",
        "order_status": "បងជួយផ្ញើលេខកម្ម៉ង់ ដើម្បីហាងពិនិត្យស្ថានភាពដែលបានកត់ត្រាណា។ សារមិនអាចបញ្ជាក់ការបង់ប្រាក់ ឬការដឹកដល់បានទេ។",
        "bargain": "នេះជាតម្លៃក្នុងហាងបង។ ការចុះថ្លៃត្រូវការម្ចាស់ហាងអនុម័តសិន មិនទាន់មានកម្ម៉ង់បញ្ចុះតម្លៃទេ។",
        "order": "បងចង់បានទំហំ និងពណ៌មួយណា? មុនបញ្ជាក់កម្ម៉ង់ សូមបងប្រាប់ចំនួន របៀបបង់ប្រាក់ លេខទូរស័ព្ទ និងអាសយដ្ឋានសិនណា។ សារនេះមិនទាន់បានបង្កើតកម្ម៉ង់ទេ។",
        "unavailable": "ទំនិញ ឬជម្រើសដែលបងចង់បានមិនមានស្តុកទេ។ បងចង់មើលជម្រើសផ្សេងទេ?",
        "choose": "បងចាប់អារម្មណ៍ជម្រើសមួយណាដែរ?",
        "stock": "មានស្តុក",
        "variants": "ជម្រើសមានស្តុក",
    },
}


_COPY_PROFESSIONAL = {
    "en": {
        **COPY["en"],
        "greeting": "Hello! How can I help with the shop’s products?",
        "choose": "Which option would you prefer?",
    },
    "km": {
        **COPY["km"],
        "greeting": "សួស្តីបង! តើបងចង់សួរអំពីទំនិញអ្វីដែរ?",
        "choose": "សូមបងជ្រើសរើសជម្រើសដែលចង់បានណា។",
    },
}
_DIRECT_INTENTS = frozenset(
    {
        "injection",
        "payment",
        "shipping",
        "handoff",
        "order_status",
        "greeting",
        "hours",
        "returns",
    }
)
_NOTE_FIELDS = {
    "shipping": "shipping_policy_reference",
    "hours": "opening_hours",
    "returns": "return_policy_reference",
}
_KM_COLORS = {"Black": "ខ្មៅ", "White": "ស", "Blue": "ខៀវ", "Red": "ក្រហម"}
_STOCK_COUNT_PHRASES = ("how many", "exact stock", "stock count", "ស្តុកប៉ុន្មាន")
_UNSAFE_LABEL_RE = re.compile(
    r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ufeff]"
)
_KHMER_CHAR_RE = re.compile(r"[\u1780-\u17ff]")


def safe_label(value, limit=64):
    return _UNSAFE_LABEL_RE.sub("", str(value or ""))[:limit]


def _product_label(product, language):
    name = (product.name_kh if language == "km" else product.name) or product.name
    return json.dumps(safe_label(name), ensure_ascii=False)


def _clarify_ambiguous_reference(result, language, fallback):
    if result.clarification != "ambiguous_product_reference":
        return fallback
    candidates = getattr(result, "clarification_candidates", ())
    if not (2 <= len(candidates) <= 4):
        return fallback
    labels = []
    for product in candidates:
        raw = (
            (product.name_kh or product.name)
            if language == "km"
            else (product.name or "")
        )
        cleaned = safe_label(raw)
        if not cleaned:
            return fallback
        if language == "en" and _KHMER_CHAR_RE.search(cleaned) is not None:
            return fallback
        labels.append(json.dumps(cleaned, ensure_ascii=False))
    if len(set(labels)) != len(labels):
        return fallback
    joined = ", ".join(labels[:-1]) + (" or " if language == "en" else " ឬ ") + labels[-1]
    if language == "en":
        return f"Did you mean {joined}? Please let me know which one you’d like."
    return f"បងសំដៅទៅលើ {joined} ដែរ? សូមបងប្រាប់ថាបងចង់មើលមួយណា។"


def _format_km_list(items):
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} និង{items[1]}"
    return ", ".join(items[:-1]) + f" និង{items[-1]}"


def _checkout_guidance(query, hits, language):
    provided = set(getattr(query, "checkout_details", ()))
    item_quantities = getattr(query, "item_quantities", ())
    sku_to_hit = {
        str(getattr(h.product, "sku", "") or "").upper(): h for h in hits
    }
    paired_items = [
        (sku_to_hit[sku.upper()], qty)
        for sku, qty in item_quantities
        if sku.upper() in sku_to_hit
    ]
    all_items_quantified = len(hits) > 1 and len(paired_items) == len(hits)

    missing = []
    if any(h.variants for h in hits):
        if not query.sizes:
            missing.append("size" if language == "en" else "ទំហំ")
        if not query.colors:
            missing.append("color" if language == "en" else "ពណ៌")
    if len(hits) > 1:
        if not all_items_quantified and query.quantity is None:
            missing.append(
                "quantity for each item"
                if language == "en"
                else "ចំនួនសម្រាប់ទំនិញនីមួយៗ"
            )
    elif query.quantity is None:
        missing.append("quantity" if language == "en" else "ចំនួន")

    if "payment_method" not in provided:
        missing.append("payment method" if language == "en" else "របៀបបង់ប្រាក់")
    if "phone" not in provided:
        missing.append("phone" if language == "en" else "លេខទូរស័ព្ទ")
    if "delivery_address" not in provided:
        missing.append("delivery address" if language == "en" else "អាសយដ្ឋានដឹក")

    if language == "en":
        if all_items_quantified:
            parts = [
                f"{qty} of {_product_label(hit.product, language)}"
                for hit, qty in paired_items
            ]
            summary = ", ".join(parts[:-1]) + f" and {parts[-1]}"
            prefix = f"For your requested {summary}, "
        elif len(hits) > 1 and query.quantity is not None:
            prefix = f"For your requested {query.quantity} of each item, "
        elif query.quantity is not None:
            prefix = f"For your requested {query.quantity}, "
        elif len(hits) > 1:
            prefix = f"To continue with these {len(hits)} items, "
        else:
            prefix = "To continue, "
        if not missing:
            return (
                prefix
                + "your selections and checkout details are noted. Please review and confirm before placing your order. No order has been created by this reply."
            )
        return (
            prefix
            + "please confirm "
            + ", ".join(missing)
            + ". No order has been created by this reply."
        )

    if all_items_quantified:
        parts = [
            f"{_product_label(hit.product, language)} ចំនួន {qty}"
            for hit, qty in paired_items
        ]
        km_prefix = f"សម្រាប់ {_format_km_list(parts)}។ "
    elif len(hits) > 1 and query.quantity is not None:
        km_prefix = f"បងចង់បាន {query.quantity} ក្នុងមួយមុខ។ "
    elif query.quantity is not None:
        km_prefix = f"បងចង់បាន {query.quantity}។ "
    elif len(hits) > 1:
        km_prefix = f"សម្រាប់ទំនិញទាំង {len(hits)} មុខនេះ "
    else:
        km_prefix = ""

    if not missing:
        return (
            km_prefix
            + "អូនបានកត់ត្រាជម្រើស និងព័ត៌មានរបស់បងហើយ។ សូមបងពិនិត្យ និងបញ្ជាក់មុនដាក់កម្ម៉ង់ណា។ សារនេះមិនទាន់បានបង្កើតកម្ម៉ង់ទេ។"
        )
    return (
        km_prefix
        + "សូមបងបញ្ជាក់ "
        + _format_km_list(missing)
        + " សិនណា។ សារនេះមិនទាន់បានបង្កើតកម្ម៉ង់ទេ។"
    )


def product_fact(hit, language, *, query=None, bot_tone="Friendly"):
    """Natural presentation over validated facts; no generated factual prose."""
    product = hit.product
    label = _product_label(product, language)
    stock = (
        min(product.stock, sum(v["stock"] for v in hit.variants if v["stock"] > 0))
        if hit.variants
        else product.stock
    )
    amount = price(product.price)
    if amount is None or type(stock) is not int or stock < 1:
        raise ValueError("Only validated available facts may be presented")
    line = (
        f"{label} costs ${amount:.2f}."
        if language == "en"
        else f"{label} តម្លៃ ${amount:.2f}"
        + ("។" if bot_tone == "Professional" else " បង។")
    )
    if hit.variants:
        choices = [
            (
                f"size {safe_label(v.get('size', ''), 16)}, {safe_label(v.get('color', ''), 16)}"
                if language == "en"
                else f"ទំហំ {safe_label(v.get('size', ''), 16)} ពណ៌{_KM_COLORS.get(str(v.get('color', '')), safe_label(v.get('color', ''), 16))}"
            )
            for v in hit.variants
            if v["stock"] > 0
        ]
        line += (
            (" Available in " if language == "en" else " នៅមាន")
            + (" or " if language == "en" else " ឬ ").join(choices[:2])
            + ("." if language == "en" else "។")
        )
    else:
        line += " It’s in stock." if language == "en" else " នៅមានក្នុងស្តុក។"
    if query and any(word in query.normalized for word in _STOCK_COUNT_PHRASES):
        line += f" {stock} available." if language == "en" else f" នៅសល់ {stock}។"
    if query and "sku" in query.tokens:
        line += f" SKU: {safe_label(product.sku, 32)}."
    return line


def render_reply(
    query,
    result,
    plan=None,
    *,
    preferences=None,
    has_history=False,
    bot_tone="Friendly",
):
    language = query.language
    copy = _COPY_PROFESSIONAL[language] if bot_tone == "Professional" else COPY[language]
    if query.intent in _DIRECT_INTENTS:
        if (
            query.intent == "greeting"
            and preferences
            and (preferences.greeting == "off" or has_history)
        ):
            return Reply(copy["clarify"], needs_clarification=True)
        note_field = _NOTE_FIELDS.get(query.intent)
        note = (
            getattr(preferences, note_field, "") if note_field and preferences else ""
        )
        if note:
            label = (
                "Shop’s saved information"
                if language == "en"
                else "ព័ត៌មានដែលហាងបានកត់ត្រា"
            )
            return Reply(
                f"{label}: {json.dumps(safe_label(note, 300), ensure_ascii=False)}\n{copy[query.intent]}"
            )
        if query.intent == "greeting" and preferences and preferences.assistant_name:
            name = safe_label(preferences.assistant_name, 64)
            return Reply(
                (
                    f"Hello! I’m {name}. What are you looking for?"
                    if language == "en"
                    else f"សួស្តីបង! អូនឈ្មោះ {name}។ បងចង់រកទំនិញអ្វីដែរ?"
                )
            )
        return Reply(copy[query.intent])
    if query.currency == "KHR":
        return Reply(copy["currency"], needs_clarification=True)
    if query.ambiguous or result.clarification:
        return Reply(
            _clarify_ambiguous_reference(result, language, copy["clarify"]),
            needs_clarification=True,
        )
    hits = result.hits
    if (
        preferences
        and preferences.recommendation_policy == "budget_only"
        and query.intent == "discovery"
        and query.budget_usd is None
    ):
        return Reply(copy["clarify"], needs_clarification=True)
    if preferences and preferences.recommendation_policy == "off":
        hits = hits[:1]
    if plan and plan.product_ids:
        chosen = set(plan.product_ids)
        hits = [hit for hit in hits if str(hit.product.id) in chosen]
    if not hits:
        if (
            result.unavailable
            and result.alternatives
            and (preferences is None or preferences.recommendation_policy != "off")
        ):
            label = (
                "Other available options (different variants/products):"
                if language == "en"
                else "ជម្រើសផ្សេងដែលមានស្តុក៖"
            )
            return Reply(
                "\n".join(
                    [
                        copy["unavailable"],
                        label,
                        *[
                            product_fact(hit, language, query=query, bot_tone=bot_tone)
                            for hit in result.alternatives[:2]
                        ],
                    ]
                ),
                needs_clarification=True,
                product_ids=tuple(str(h.product.id) for h in result.alternatives[:2]),
            )
        return Reply(
            copy["unavailable"] if result.unavailable else copy["clarify"],
            needs_clarification=True,
        )
    card_limit = (
        4
        if query.intent == "compare"
        or getattr(query, "multi_reference", False)
        or len(getattr(query, "item_quantities", ())) > 1
        else 3
    )
    visible_hits = hits[:card_limit]
    rows = [
        product_fact(hit, language, query=query, bot_tone=bot_tone)
        for hit in visible_hits
    ]
    tail = (
        copy[query.intent] if query.intent in {"order", "bargain"} else copy["choose"]
    )
    if query.intent == "order":
        tail = _checkout_guidance(query, visible_hits, language)
    if query.intent in {"price", "availability"} and len(rows) == 1:
        return Reply(rows[0], product_ids=(str(visible_hits[0].product.id),))
    if query.intent == "compare" and len(rows) >= 2:
        tail = (
            "Which matters more to you: price, size or color?"
            if language == "en"
            else "បងចង់ផ្តោតលើតម្លៃ ទំហំ ឬពណ៌ជាងគេ?"
        )
    if query.budget_usd is not None and query.intent == "discovery":
        tail = (
            "These fit your budget. Which would you like to look at?"
            if language == "en"
            else "ទាំងនេះស្ថិតក្នុងថវិកាបង។ បងចង់មើលមួយណាដែរ?"
        )
    text = "\n".join([*rows, tail])
    # Remove whole cards instead of clipping a price/claim halfway through.
    while len(text) > 450 and len(text.encode("utf-16-le")) // 2 > 900 and len(rows) > 1:
        rows.pop()
        text = "\n".join([*rows, tail])
    return Reply(
        text, product_ids=tuple(str(h.product.id) for h in visible_hits[: len(rows)])
    )
