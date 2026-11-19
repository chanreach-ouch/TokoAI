"""Offline aggregate assessment only; never connects to Redis or reads live logs.

Feed an operator-collected, sanitized JSON snapshot on stdin. Output contains
only fixed metric names and numeric values. Collection/provisioning is separate.
"""
import argparse
from datetime import datetime, timezone
import json
import math
import sys


def number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def replay_failure(lines):
    """Recognize AOF load errors, including EXEC ACL errors on nearby lines."""
    if not isinstance(lines, list) or len(lines) > 1000:
        raise ValueError("Bounded startup log lines required")
    context = 0
    for line in lines:
        if not isinstance(line, str) or len(line) > 4096:
            raise ValueError("Bounded startup log lines required")
        line = line.lower()
        if any(term in line for term in ("error reading the aof", "bad file format reading", "short read while loading", "unrecoverable error reading the append only file")):
            return True
        if any(term in line for term in ("loading aof", "reading the aof", "append only file", "appendonly.aof")):
            context = 8
        if context and any(term in line for term in ("noperm", "execabort", "acl rules changed", "acls rules changed")):
            return True
        context = max(0, context - 1)
    return False


def assess(snapshot, now=None):
    if not isinstance(snapshot, dict):
        raise ValueError("Aggregate object required")
    allowed = {"observed_at", "persistence", "memory", "stats", "startup_log_lines", "worker_heartbeat_age_seconds", "backup"}
    if set(snapshot) - allowed:
        raise ValueError("Unexpected aggregate fields")
    persistence = snapshot.get("persistence", {})
    memory = snapshot.get("memory", {})
    stats = snapshot.get("stats", {})
    backup = snapshot.get("backup", {})
    if any(not isinstance(x, dict) for x in (persistence, memory, stats, backup)):
        raise ValueError("Aggregate sections must be objects")
    healthy = (type(persistence.get("aof_enabled")) is int and persistence["aof_enabled"] == 1
               and type(persistence.get("loading")) is int and persistence["loading"] == 0
               and persistence.get("aof_last_write_status") == "ok"
               and persistence.get("aof_last_bgrewrite_status") == "ok"
               and persistence.get("rdb_last_bgsave_status") == "ok")
    log_observed = bool(snapshot.get("startup_log_lines"))
    replay_error = replay_failure(snapshot["startup_log_lines"]) if "startup_log_lines" in snapshot else False
    age = snapshot.get("worker_heartbeat_age_seconds")
    used, maximum = memory.get("used_memory"), memory.get("maxmemory")
    capacity_known = number(used) and number(maximum) and maximum > 0
    evicted = stats.get("evicted_keys")
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("Timezone-aware clock required")
    observed = None
    try:
        captured = datetime.fromisoformat(snapshot.get("observed_at", "").replace("Z", "+00:00"))
        if captured.tzinfo is not None and number((now - captured).total_seconds()):
            observed = captured.timestamp()
    except (ValueError, TypeError, AttributeError):
        pass
    backup_age = None
    try:
        created = datetime.fromisoformat(backup.get("created_at", "").replace("Z", "+00:00"))
        if created.tzinfo is not None:
            delta = (now - created).total_seconds()
            if number(delta):
                backup_age = delta
    except (ValueError, TypeError, AttributeError):
        pass
    return {
        "tokoai_operational_snapshot_timestamp_seconds": observed if observed is not None else 0,
        "tokoai_redis_persistence_healthy": int(healthy and not replay_error),
        "tokoai_redis_replay_log_observed": int(log_observed),
        "tokoai_redis_aof_replay_error": int(replay_error),
        "tokoai_redis_capacity_observed": int(capacity_known),
        "tokoai_redis_memory_utilization_ratio": used / maximum if capacity_known else 0,
        "tokoai_redis_evictions_observed": int(number(evicted)),
        "tokoai_redis_evicted_keys": evicted if number(evicted) else 0,
        "tokoai_worker_heartbeat_present": int(number(age) and age <= 30),
        "tokoai_backup_timestamp_valid": int(backup_age is not None),
        "tokoai_backup_age_seconds": backup_age if backup_age is not None else 0,
        "tokoai_backup_verified": int(backup_age is not None and backup.get("integrity_verified") is True),
    }


def render(values):
    return "".join(f"# TYPE {name} gauge\n{name} {value}\n" for name, value in sorted(values.items()))


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    # Read a bounded snapshot, never a file path, URL, credential or live service.
    raw = sys.stdin.buffer.read(262145)
    if len(raw) > 262144:
        raise ValueError("Aggregate snapshot exceeds limit")
    print(render(assess(json.loads(raw))), end="")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("Aggregate readiness assessment failed; input withheld", file=sys.stderr)
        raise SystemExit(1) from None
