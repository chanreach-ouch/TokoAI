"""Validated merchant style/policy references; never security or business authority."""

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class AIPreferences(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    preferred_language: Literal["auto", "km", "en"] = "auto"
    greeting: Literal["once", "off"] = "once"
    recommendation_policy: Literal["relevant", "budget_only", "off"] = "relevant"
    bulk_handoff_quantity: int = Field(default=10, ge=2, le=100)
    business_information: str = Field(default="", max_length=1000)
    shipping_policy_reference: str = Field(default="", max_length=500)
    payment_policy_reference: str = Field(default="", max_length=500)
    assistant_name: str = Field(default="", max_length=64)
    opening_hours: str = Field(default="", max_length=300)
    return_policy_reference: str = Field(default="", max_length=500)


def read_preferences(shop):
    rules = shop.escalation_rules or {}
    raw = rules.get("ai_preferences", {})
    if (
        not raw
        and type(rules.get("bulk_order_threshold_qty")) is int
        and 2 <= rules["bulk_order_threshold_qty"] <= 100
    ):
        raw = {"bulk_handoff_quantity": rules["bulk_order_threshold_qty"]}
    try:
        return AIPreferences.model_validate(raw)
    except (ValidationError, TypeError):
        # Do not overwrite malformed legacy settings or let them widen automation.
        return AIPreferences(recommendation_policy="off", greeting="off")
