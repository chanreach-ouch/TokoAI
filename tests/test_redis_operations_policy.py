"""Offline operational checks never certify absent telemetry as healthy."""
from datetime import datetime, timezone
import importlib.util
from pathlib import Path

import pytest


def policy():
    spec = importlib.util.spec_from_file_location("ops_readiness_test", Path(__file__).parents[1] / "scripts/ops/redis_readiness.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NOW = datetime(2026, 11, 13, 12, tzinfo=timezone.utc)


def snapshot():
    return {"observed_at": "2026-11-13T12:00:00Z", "persistence": {"aof_enabled": 1, "loading": 0, "aof_last_write_status": "ok", "aof_last_bgrewrite_status": "ok", "rdb_last_bgsave_status": "ok"},
            "memory": {"used_memory": 80, "maxmemory": 100}, "stats": {"evicted_keys": 0},
            "startup_log_lines": ["Reading the AOF base file", "DB loaded from append only file"],
            "worker_heartbeat_age_seconds": 10,
            "backup": {"created_at": "2026-11-13T11:00:00Z", "integrity_verified": True}}


def test_healthy_synthetic_aggregate_has_known_capacity_and_verified_backup():
    values = policy().assess(snapshot(), NOW)
    assert values["tokoai_redis_persistence_healthy"] == 1
    assert values["tokoai_redis_memory_utilization_ratio"] == 0.8
    assert values["tokoai_backup_age_seconds"] == 3600
    assert values["tokoai_backup_verified"] == 1


@pytest.mark.parametrize("field,value", [("aof_enabled", 0), ("aof_enabled", True), ("loading", 1), ("aof_last_write_status", "err"), ("aof_last_bgrewrite_status", "err"), ("rdb_last_bgsave_status", "err")])
def test_bad_or_unproven_persistence_fails_closed(field, value):
    data = snapshot()
    data["persistence"][field] = value
    assert policy().assess(data, NOW)["tokoai_redis_persistence_healthy"] == 0


@pytest.mark.parametrize("lines", [["Reading the AOF file", "-NOPERM ACLs rules changed"], ["Error reading the AOF file"], ["Unrecoverable error reading the append only file"], ["Loading AOF", "EXECABORT"]])
def test_replay_error_never_echoes_customer_content(lines):
    data = snapshot()
    data["startup_log_lines"] = lines + ["synthetic-private-token-and-customer-record"]
    values = policy().assess(data, NOW)
    assert values["tokoai_redis_aof_replay_error"] == 1
    assert values["tokoai_redis_persistence_healthy"] == 0
    assert "synthetic-private" not in policy().render(values)


def test_normal_permission_denial_is_not_automatically_an_aof_replay_error():
    assert not policy().replay_failure(["NOPERM normal application command denied"])


def test_missing_telemetry_is_explicitly_unobserved():
    values = policy().assess({}, NOW)
    for name in ["tokoai_redis_persistence_healthy", "tokoai_redis_capacity_observed", "tokoai_redis_replay_log_observed", "tokoai_redis_evictions_observed", "tokoai_backup_timestamp_valid", "tokoai_backup_verified", "tokoai_worker_heartbeat_present"]:
        assert values[name] == 0


@pytest.mark.parametrize("timestamp", ["2026-11-14T12:00:00Z", "2026-11-13T11:00:00", "invalid", None])
def test_invalid_or_future_backup_never_appears_fresh(timestamp):
    data = snapshot()
    data["backup"]["created_at"] = timestamp
    values = policy().assess(data, NOW)
    assert values["tokoai_backup_timestamp_valid"] == 0
    assert values["tokoai_backup_verified"] == 0


@pytest.mark.parametrize("value", [0, -1, True, float('nan'), float('inf'), "100"])
def test_unbounded_or_invalid_maxmemory_cannot_claim_capacity(value):
    data = snapshot()
    data["memory"]["maxmemory"] = value
    assert policy().assess(data, NOW)["tokoai_redis_capacity_observed"] == 0


def test_unknown_fields_and_oversized_lines_are_rejected_without_echo():
    with pytest.raises(ValueError, match="Unexpected aggregate"):
        policy().assess({"credential": "synthetic-private"}, NOW)
    with pytest.raises(ValueError, match="Bounded startup"):
        policy().replay_failure(["x" * 4097])


def test_frozen_snapshot_remains_detectably_old_and_empty_logs_unobserved():
    data = snapshot()
    data["observed_at"] = "2026-11-13T10:00:00Z"
    data["startup_log_lines"] = []
    values = policy().assess(data, NOW)
    assert NOW.timestamp() - values["tokoai_operational_snapshot_timestamp_seconds"] == 7200
    assert values["tokoai_redis_replay_log_observed"] == 0


@pytest.mark.parametrize("content", [b'{"credential":"synthetic-private-marker"}', b'invalid-synthetic-private-marker', b'x' * 262145], ids=['unknown-field', 'invalid-json', 'oversized'])
def test_cli_failure_withholds_input_and_does_not_create_output(content):
    import subprocess
    import sys

    path = Path(__file__).parents[1] / "scripts/ops/redis_readiness.py"
    result = subprocess.run([sys.executable, str(path)], input=content, capture_output=True, timeout=10)
    assert result.returncode == 1 and not result.stdout
    assert b'synthetic-private-marker' not in result.stderr
    assert b'input withheld' in result.stderr
