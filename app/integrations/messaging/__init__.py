"""Documented wire contracts; registering an adapter never enables live delivery."""
from app.integrations.messaging.contracts import CAPABILITIES, NormalizedEvent, ProviderError

__all__ = ["CAPABILITIES", "NormalizedEvent", "ProviderError"]
