"""Carrier contracts are unverified: production never books or invents labels."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CarrierResult:
    kind: str  # disabled / rejected (proven no booking) / ambiguous
    code: str

    def validated(self):
        if self.kind == "disabled":
            return CarrierResult("disabled", "carrier_disabled")
        if self.kind == "rejected" and self.code in {
            "rate_limited",
            "unavailable",
            "invalid_request",
        }:
            return self
        return CarrierResult("ambiguous", "booking_outcome_unknown")


class DisabledCarrierAdapter:
    async def book(self, **kwargs):
        return CarrierResult("disabled", "carrier_disabled")


async def generate_jnt_waybill(*args, **kwargs):
    raise RuntimeError(
        "Live J&T booking is disabled; use authorized manual fulfillment"
    )


async def generate_vet_waybill(*args, **kwargs):
    raise RuntimeError(
        "Live VET booking is disabled; use authorized manual fulfillment"
    )
