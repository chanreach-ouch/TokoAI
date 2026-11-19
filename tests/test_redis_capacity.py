"""Capacity proposals account for retained entries, RSS and fork/disk overhead."""
import importlib.util
from pathlib import Path

import pytest


def calculator():
    spec = importlib.util.spec_from_file_location('redis_capacity_test', Path(__file__).parents[1] / 'scripts/ops/redis_capacity.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def measurements():
    return dict(baseline_bytes=1000, families=[dict(peak_entries=100, bytes_per_entry=10)], target_utilization=0.5,
                rss_multiplier=1.25, fork_cow_bytes=1000, client_buffer_bytes=100, aof_buffer_bytes=200,
                aof_bytes=10000, rewrite_extra_bytes=10000, backup_retained_bytes=30000, disk_margin_bytes=5000)


def test_small_synthetic_envelope_accounts_for_every_memory_and_disk_component():
    result = calculator().plan(measurements())
    assert result == dict(dataset_bytes=2000, minimum_maxmemory_bytes=4000, minimum_container_bytes=6300,
                          minimum_persistence_disk_bytes=55000, production_approved=False)


@pytest.mark.parametrize('field', ['baseline_bytes', 'fork_cow_bytes', 'client_buffer_bytes', 'aof_buffer_bytes'])
def test_larger_working_set_or_fork_overhead_increases_container_budget(field):
    data = measurements()
    before = calculator().plan(data)
    data[field] *= 2
    assert calculator().plan(data)['minimum_container_bytes'] > before['minimum_container_bytes']


@pytest.mark.parametrize('bad', [-1, True, float('nan'), float('inf'), '100', 10**16])
def test_invalid_measurements_cannot_generate_limits(bad):
    data = measurements()
    data['baseline_bytes'] = bad
    with pytest.raises(ValueError):
        calculator().plan(data)


def test_missing_measurements_and_unbounded_target_cannot_claim_safety():
    for key, value in [('target_utilization', 1), ('target_utilization', 0), ('rss_multiplier', 0.9), ('families', [])]:
        data = measurements()
        data[key] = value
        with pytest.raises(ValueError):
            calculator().plan(data)
    data = measurements()
    del data['fork_cow_bytes']
    with pytest.raises(ValueError):
        calculator().plan(data)
