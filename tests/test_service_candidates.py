"""Derived data images cannot bypass recipe/ownership or advisory-cache guards."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


@pytest.fixture
def scan(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("service_candidate_test", ROOT / "scripts/ci/candidate_scan.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("mutation", [None, "recipe", "user", "source", "label", "entrypoint"])
def test_redis_candidate_requires_exact_reviewed_source_and_nonroot_core(scan, monkeypatch, mutation):
    recipe = ROOT / "docs/development/Dockerfile.redis-zlib.proposed"
    state = {"recipe": "redis.zlib", "recipe_sha256": hashlib.sha256(recipe.read_bytes()).hexdigest()}
    raw = {"Config": {"User": "999:1000", "Entrypoint": ["redis-server"], "Labels": {"io.tokoai.synthetic.only": "true"}}}
    if mutation == "recipe":
        state["recipe"] = "backend.alpine"
    elif mutation == "user":
        raw["Config"]["User"] = "0"
    elif mutation == "source":
        state["recipe_sha256"] = "0" * 64
    elif mutation == "label":
        raw["Config"]["Labels"] = {}
    elif mutation == "entrypoint":
        raw["Config"]["Entrypoint"] = ["docker-entrypoint.sh"]
    monkeypatch.setattr(scan, "candidate", lambda *a: (state, ROOT, raw))
    if mutation:
        with pytest.raises(RuntimeError):
            scan.service_candidate(None, Path("fixture"), "redis")
    else:
        assert scan.service_candidate(None, Path("fixture"), "redis")[0] is state


def test_pg_candidate_requires_dedicated_postgres_uid(scan, monkeypatch):
    state = {"recipe": "postgres.alpine", "recipe_sha256": hashlib.sha256((ROOT / "scripts/ci/candidates/Dockerfile.postgres.alpine").read_bytes()).hexdigest()}
    raw = {"Config": {"User": "70:70", "Labels": {"io.tokoai.synthetic.only": "true"}}}
    monkeypatch.setattr(scan, "candidate", lambda *a: (state, ROOT, raw))
    scan.service_candidate(None, Path("fixture"), "postgres")
    raw["Config"]["User"] = "10001:10001"
    with pytest.raises(RuntimeError):
        scan.service_candidate(None, Path("fixture"), "postgres")


@pytest.mark.parametrize("mutation", [None, "tag", "source", "user", "entrypoint", "synthetic"])
def test_ci_redis_replay_checks_exact_private_source(scan, mutation):
    spec = importlib.util.spec_from_file_location("private_redis_review_test", ROOT / "scripts/ci/redis_replay.py")
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    run = "a" * 32
    raw = {"RepoTags": ["tokoai-ci-" + run[:12] + "-redis:test"], "Config": {
        "User": "999:1000", "Entrypoint": ["redis-server"], "Labels": {
            "io.tokoai.ci.run": run, "io.tokoai.synthetic.only": "true",
            "io.tokoai.source.recipe.sha256": hashlib.sha256((ROOT / "docs/development/Dockerfile.redis-zlib.proposed").read_bytes()).hexdigest()}}}
    if mutation == "tag":
        raw["RepoTags"] = ["redis:latest"]
    elif mutation == "source":
        raw["Config"]["Labels"]["io.tokoai.source.recipe.sha256"] = "0" * 64
    elif mutation == "synthetic":
        raw["Config"]["Labels"]["io.tokoai.synthetic.only"] = "false"
    elif mutation == "user":
        raw["Config"]["User"] = "root"
    elif mutation == "entrypoint":
        raw["Config"]["Entrypoint"] = ["docker-entrypoint.sh"]
    if mutation:
        with pytest.raises(RuntimeError):
            replay.reviewed_redis(raw)
    else:
        replay.reviewed_redis(raw)


def test_advisory_cache_reuse_requires_current_protocol_marker(scan, tmp_path):
    base = tmp_path / ".venv"
    base.mkdir()
    path = base / "current-cache"
    assert scan.cache_directory(path, tmp_path) == path
    assert scan.cache_directory(path, tmp_path) == path
    marker = path / "tokoai-cache-owner.json"
    saved = json.loads(marker.read_text())
    saved["scanner_version"] = "unreviewed"
    marker.write_text(json.dumps(saved))
    with pytest.raises(RuntimeError, match="unknown or differently"):
        scan.cache_directory(path, tmp_path)


@pytest.mark.parametrize("kind", ["outside", "unknown-directory"])
def test_cache_cannot_target_other_source_or_retained_directories(scan, tmp_path, kind):
    (tmp_path / ".venv").mkdir()
    path = tmp_path / ("app" if kind == "outside" else ".venv/retained-evidence")
    path.mkdir()
    (path / "evidence.txt").write_text("retained")
    with pytest.raises(RuntimeError):
        scan.cache_directory(path, tmp_path)
    assert (path / "evidence.txt").read_text() == "retained"
