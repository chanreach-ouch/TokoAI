from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.services.orders import Checkout, OrderError, choose_variant, delivery_fee, money


def checkout(**changes):
    return Checkout(**({
        "sku": "TEE-A", "quantity": 1, "payment_method": "COD", "size": "M", "color": "Black",
        "customer_phone": "012345678", "delivery_address": "Street 1, Toul Kork",
        "delivery_city": "Phnom Penh",
    } | changes))


@pytest.mark.parametrize("changes", [
    {"quantity": 0}, {"quantity": -1}, {"quantity": 101}, {"quantity": True},
    {"quantity": 1.5}, {"quantity": "1"}, {"sku": " "},
    {"customer_phone": "unknown"}, {"delivery_address": ""}, {"delivery_city": ""},
    {"expected_unit_price": "NaN"}, {"expected_unit_price": "-1"}, {"expected_unit_price": "1.001"},
    {"payment_method": "FREE"}, {"discount": 10},
])
def test_checkout_argument_validation(changes):
    with pytest.raises(ValidationError):
        checkout(**changes)


def test_phone_and_delivery_fee_are_deterministic():
    assert checkout(customer_phone="+855 12 345 678").customer_phone == "012345678"
    assert str(delivery_fee("Siem Reap")) == "2.50"
    assert str(delivery_fee("Ratanakiri")) == "3.00"
    with pytest.raises(OrderError):
        delivery_fee("shipping")  # pp embedded in shipping is not Phnom Penh.


@pytest.mark.parametrize("variants,options", [
    ([{"size":"M","color":"Black","stock":0}], {}),
    ([{"size":"M","color":"Black","stock":3},{"size":"M","color":"Black","stock":4}], {}),
    ([{"size":"M","color":"Black","stock":True}], {}),
    ([], {}),
    ([{"size":"M","color":"Black","stock":3}], {"size":"L"}),
    ([{"size":"M","color":"Black","style":"A","stock":3},{"size":"M","color":"Black","style":"B","stock":3}], {}),
])
def test_unavailable_or_ambiguous_variant_is_rejected(variants, options):
    with pytest.raises(OrderError):
        choose_variant(SimpleNamespace(variants=variants), checkout(**options))


def test_additional_variant_options_select_one_exact_variant():
    product = SimpleNamespace(variants=[
        {"size":"M","color":"Black","style":"A","stock":3},
        {"size":"M","color":"Black","style":"B","stock":3},
    ])
    variants, index = choose_variant(product, checkout(variant_options={"style":"B"}))
    assert index == 1 and variants == product.variants and variants is not product.variants


@pytest.mark.parametrize("value", [0, -1, float("inf"), float("nan"), 1e100, 1.001])
def test_invalid_prices_fail_closed(value):
    with pytest.raises(OrderError):
        money(value)
