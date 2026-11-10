import pytest
from pydantic import ValidationError

from app.integrations.logistics import CarrierResult
from app.services.fulfillment import FulfillmentCommand


@pytest.mark.parametrize(
    "changes",
    [
        {"funds_received": "true"},
        {"handover_confirmed": 1},
        {"amount": "NaN"},
        {"amount": "0"},
        {"amount": "1.001"},
        {"carrier": "invented"},
        {"tracking_number": "../../outside"},
        {"note": " "},
        {"currency": "KHR"},
    ],
)
def test_manual_command_rejects_unsafe_or_ambiguous_evidence(changes):
    with pytest.raises(ValidationError):
        FulfillmentCommand.model_validate(
            {"action": "collect_cod", "note": "Checked merchant records", **changes}
        )


def test_unverified_carrier_success_cannot_create_tracking_or_confirm_a_booking():
    assert CarrierResult("accepted", "success").validated().kind == "ambiguous"
    assert CarrierResult("rejected", "unknown").validated().kind == "ambiguous"
    assert CarrierResult("disabled", "anything").validated().code == "carrier_disabled"
