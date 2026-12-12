"""Process aggregates only: no tenant IDs, prompts, job arguments or credentials."""

from collections import Counter

COUNTS = Counter()


def record(outcome, elapsed_ms=0, response=None):
    if outcome not in {
        "ok",
        "timeout",
        "provider_error",
        "invalid_plan",
        "rejected_tool",
        "local_reply",
    }:
        raise ValueError("Unknown AI metric outcome")
    COUNTS["tokoai_ai_" + outcome + "_total"] += 1
    if outcome in {"ok", "timeout", "provider_error"}:
        COUNTS["tokoai_ai_latency_ms_total"] += max(0, elapsed_ms)
    usage = getattr(response, "usage_metadata", None)
    for attribute, suffix in [
        ("prompt_token_count", "input_tokens"),
        ("candidates_token_count", "output_tokens"),
    ]:
        value = getattr(usage, attribute, None)
        if type(value) is int and value >= 0:
            COUNTS["tokoai_ai_observed_" + suffix + "_total"] += value


def metrics():
    return dict(COUNTS)
