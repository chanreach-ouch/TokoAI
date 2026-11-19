"""Operational alerts retain the actual privacy-safe metric and review contracts."""
import json
import logging
from pathlib import Path

import yaml

from app.core.observability import SafeJSONFormatter


def test_exception_tracebacks_and_unsafe_fields_never_enter_json_logs():
    try:
        raise ValueError("synthetic-private-customer-credential")
    except ValueError:
        import sys
        record = logging.LogRecord("fixture", logging.ERROR, "private", 1, "synthetic-private-message", (), sys.exc_info())
    record.route = "/unsafe?token=synthetic-private"
    record.request_id = "x" * 200
    result = SafeJSONFormatter().format(record)
    assert "synthetic-private" not in result
    payload = json.loads(result)
    assert "route" not in payload and "request_id" not in payload


def test_alerts_cover_failures_and_preserve_manual_review_instructions():
    root = Path(__file__).parents[1]
    document = yaml.safe_load((root / "ops/alerts.yml").read_text())
    rules = {r["alert"]: r for group in document["groups"] for r in group["rules"]}
    expected = {"TokoAIMetricsUnavailable", "TokoAIAmbiguousDelivery", "TokoAIInboundBacklog",
                "TokoAIProcessingReview", "TokoAIPaymentReview", "TokoAIWorkerFailures",
                "TokoAIAuthorizationSpike", "TokoAIPaymentRejections", "TokoAIRedisPersistenceFailure",
                "TokoAIOperationalCollectorUnavailable", "TokoAIRedisTelemetryUnknown",
                "TokoAIRedisMemoryPressure", "TokoAIARQBacklog", "TokoAIWorkerHeartbeatMissing",
                "TokoAIBackupUnverifiedOrStale"}
    assert expected <= rules.keys()
    assert rules["TokoAIAmbiguousDelivery"]["labels"]["severity"] == "critical"
    assert "do not resend" in rules["TokoAIAmbiguousDelivery"]["annotations"]["summary"]
    assert "never settle from receipt OCR" in rules["TokoAIPaymentReview"]["annotations"]["summary"]
    for rule in rules.values():
        assert rule["for"] and set(rule["labels"]) == {"severity"}
    assert 'absent_over_time' in rules['TokoAIOperationalCollectorUnavailable']['expr']
    assert 'timestamp_seconds' in rules['TokoAIOperationalCollectorUnavailable']['expr']
    assert 'never replay' in rules['TokoAIRedisPersistenceFailure']['annotations']['summary']
