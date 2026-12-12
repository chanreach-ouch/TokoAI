"""Only existing deterministic services may execute these model suggestions."""

import re
from google.genai import types
from app.agent.language import analyze, normalize, contains, COLORS


def source_confirms_checkout(request, current_text, user_history=()):
    current = analyze(current_text)
    if current.intent != "order" or current.ambiguous:
        return False
    source = " ".join([*user_history, current_text])[-7000:]
    query = analyze(source)
    if (
        query.ambiguous
        or query.quantity != request.quantity
        or contains(normalize(source), "cancel")
    ):
        return False
    if not contains(normalize(source), request.sku):
        return False
    digits = source.translate(str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789"))
    phone = re.sub(r"\D", "", request.customer_phone)
    if not re.search(r"(?<!\d)" + re.escape(phone) + r"(?!\d)", digits):
        return False
    if normalize(request.delivery_address) not in normalize(source):
        return False
    city = normalize(request.delivery_city)
    aliases = ("phnom penh", "ភ្នំពេញ", "pp") if city == "phnom penh" else (city,)
    if not any(contains(normalize(source), item) for item in aliases):
        return False
    if not contains(normalize(source), request.payment_method):
        return False
    if request.size and request.size.upper() not in query.sizes:
        return False
    if request.color:
        supported = COLORS.get(request.color.title(), (request.color,))
        if not any(contains(normalize(source), item) for item in supported):
            return False
    selectors = dict(request.variant_options or {})
    if request.variant_sku:
        selectors["sku"] = request.variant_sku
    if any(not contains(normalize(source), str(value)) for value in selectors.values()):
        return False
    return True


def source_confirms_offer(text, amount):
    from decimal import Decimal, InvalidOperation

    query = analyze(text)
    if (
        query.intent != "bargain"
        or query.ambiguous
        or query.currency == "KHR"
        or type(amount) is bool
    ):
        return False
    try:
        offered = Decimal(str(amount))
        if not offered.is_finite() or offered <= 0 or offered.as_tuple().exponent < -2:
            return False
        values = re.findall(
            r"(?:\$\s*|(?:offer|offered|USD)\s*)(\d+(?:\.\d{1,2})?)(?![\d.])",
            query.normalized,
            re.I,
        )
        return any(Decimal(value) == offered for value in values)
    except (InvalidOperation, ValueError):
        return False


def declarations():
    checkout = {
        name: types.Schema(type=kind)
        for name, kind in {
            "sku": types.Type.STRING,
            "quantity": types.Type.INTEGER,
            "payment_method": types.Type.STRING,
            "delivery_city": types.Type.STRING,
            "customer_phone": types.Type.STRING,
            "delivery_address": types.Type.STRING,
            "size": types.Type.STRING,
            "color": types.Type.STRING,
            "variant_sku": types.Type.STRING,
            "expected_unit_price": types.Type.NUMBER,
        }.items()
    }
    return types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="create_order",
                description="Prepare a pending order only after explicit buyer confirmation of exact source checkout details; server checks authority, price, stock, idempotency and current policy.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties=checkout,
                    required=[
                        "sku",
                        "quantity",
                        "payment_method",
                        "delivery_city",
                        "customer_phone",
                        "delivery_address",
                    ],
                ),
            ),
            types.FunctionDeclaration(
                name="negotiate_price",
                description="Record an offer for merchant review. Never grants a discount.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "sku": types.Schema(type=types.Type.STRING),
                        "buyer_offered_price": types.Schema(type=types.Type.NUMBER),
                    },
                    required=["sku", "buyer_offered_price"],
                ),
            ),
            types.FunctionDeclaration(
                name="confirm_payment_slip",
                description="Acknowledge UNVERIFIED evidence only. No payment/order/inventory effect.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "bank_name": types.Schema(type=types.Type.STRING),
                        "amount": types.Schema(type=types.Type.NUMBER),
                    },
                    required=["bank_name", "amount"],
                ),
            ),
            types.FunctionDeclaration(
                name="escalate_to_human",
                description="Pause automation for current conversation; no promise of immediate staff response.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={"reason": types.Schema(type=types.Type.STRING)},
                    required=["reason"],
                ),
            ),
        ]
    )
