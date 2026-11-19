"""Offline capacity arithmetic from explicit aggregate measurements; no defaults
are production-approved. This tool never connects, sizes from private records,
sets limits, or emits executable deployment commands.
"""
import argparse
import json
import math
import sys


def quantity(value):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 10**15:
        raise ValueError("Finite nonnegative aggregate quantity required")
    return value


def plan(data):
    required = {"baseline_bytes", "families", "target_utilization", "rss_multiplier", "fork_cow_bytes", "client_buffer_bytes", "aof_buffer_bytes", "aof_bytes", "rewrite_extra_bytes", "backup_retained_bytes", "disk_margin_bytes"}
    if not isinstance(data, dict) or set(data) != required:
        raise ValueError("Explicit complete capacity measurements required")
    if not isinstance(data['families'], list) or not 1 <= len(data['families']) <= 100:
        raise ValueError("Bounded measured key families required")
    target = quantity(data['target_utilization'])
    rss = quantity(data['rss_multiplier'])
    if not 0 < target <= 0.8 or rss < 1:
        raise ValueError("Headroom and RSS multiplier must be conservative")
    dataset = quantity(data['baseline_bytes'])
    for family in data['families']:
        if not isinstance(family, dict) or set(family) != {'peak_entries', 'bytes_per_entry'}:
            raise ValueError("Only aggregate entry counts and sizes are accepted")
        count, size = quantity(family['peak_entries']), quantity(family['bytes_per_entry'])
        if not size:
            raise ValueError("Measured per-entry bytes must be positive")
        dataset += count * size
    maximum = math.ceil(dataset / target)
    extra = sum(quantity(data[k]) for k in ['fork_cow_bytes', 'client_buffer_bytes', 'aof_buffer_bytes'])
    disk = sum(quantity(data[k]) for k in ['aof_bytes', 'rewrite_extra_bytes', 'backup_retained_bytes', 'disk_margin_bytes'])
    return {'dataset_bytes': math.ceil(dataset), 'minimum_maxmemory_bytes': maximum,
            'minimum_container_bytes': math.ceil(maximum * rss + extra),
            'minimum_persistence_disk_bytes': math.ceil(disk), 'production_approved': False}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        raise ValueError("Aggregate plan exceeds limit")
    print(json.dumps(plan(json.loads(raw))))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        print('Capacity assessment failed; input withheld', file=sys.stderr)
        raise SystemExit(1) from None
