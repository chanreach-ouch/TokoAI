"""CI boundaries: no provider access or mutation of retained Docker resources."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_node_security_patch_pins_and_lock_contract_cannot_drift():
    version = (ROOT / "frontend/.nvmrc").read_text().strip()
    package = json.loads((ROOT / "frontend/package.json").read_text())
    lock = json.loads((ROOT / "frontend/package-lock.json").read_text())
    pin = json.loads((ROOT / "scripts/ci/pins.json").read_text())["node"]
    assert version == "24.22.3"
    assert package["engines"] == lock["packages"][""]["engines"]
    assert package["engines"]["node"] == f">={version} <25"
    assert package["packageManager"] == "npm@" + package["engines"]["npm"]
    assert pin == f"node:{version}-alpine@sha256:116b800c3754b440ee0aa3ed2f20f5bf3d99a554bfd9adeea09ea8017f6e85f5"
    stages = [line.split()[1] for line in (ROOT / "Dockerfile.frontend").read_text().splitlines() if line.startswith("FROM ")]
    assert len(stages) == 3 and all(stage == pin for stage in stages)
    assert "node-version-file: frontend/.nvmrc" in (ROOT / ".github/workflows/ci.yml").read_text()


def test_backend_build_context_contains_node_policy_inputs_without_frontend_env_or_dependencies(tmp_path):
    target = module("synthetic").context(tmp_path)
    for name in ("Dockerfile.frontend", "frontend/.nvmrc", "frontend/package.json", "frontend/package-lock.json", "ops/alerts.yml", "ops/prometheus.proposed.yml", "ops/tls/nginx.conf.template", "scripts/ops/redis_readiness.py", "scripts/ops/redis_capacity.py", "scripts/ops/batch6_acceptance.py", "scripts/ci/candidates/Dockerfile.postgres.alpine", "docs/development/Dockerfile.redis-zlib.proposed"):
        assert (target / name).read_bytes() == (ROOT / name).read_bytes()
    assert not (target / "frontend/node_modules").exists()
    assert not (target / "frontend/src").exists()
    assert not (target / ".env").exists()


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts/ci" / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def test_workflow_stays_unprivileged_and_uses_full_action_hashes():
    module("workflow_policy").validate((ROOT / ".github/workflows/ci.yml").read_text())


@pytest.mark.parametrize("old,new", [
    ("contents: read", "contents: write"),
    ("pull_request:", "pull_request_target:"),
    ("persist-credentials: false", "persist-credentials: true"),
    ("package-manager-cache: false", "package-manager-cache: true"),
    ("actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803", "actions/checkout@v4"),
    ("ubuntu-24.04", "self-hosted"),
    ("python scripts/ci/synthetic.py", "docker compose up -d"),
    ("python scripts/ci/synthetic.py", "echo '${{ secrets.PRODUCTION_KEY }}'"),
    ("--require-go", "--only-preparation"),
    ("feature/batch-7-development", '"*"'),
])
def test_workflow_rejects_privilege_secret_and_targeting_regressions(old, new):
    text = (ROOT / ".github/workflows/ci.yml").read_text()
    assert old in text
    with pytest.raises((AssertionError, KeyError)):
        module("workflow_policy").validate(text.replace(old, new))


@pytest.mark.parametrize("change", ["other-run", "legacy-volume", "legacy-bind", "socket", "published-port", "privileged", "restart"])
def test_scoped_docker_operations_refuse_unsafe_resource(change):
    synthetic = module("synthetic")
    state = {"run": "fresh-run", "volumes": ["new-pg", "new-redis"], "root": str(ROOT / ".venv/fresh-ci-fixture")}
    raw = {"Config": {"Labels": {synthetic.LABEL: state["run"]}}, "HostConfig": {"RestartPolicy": {"Name": "no"}, "Privileged": False, "PortBindings": {}}, "Mounts": []}
    if change == "other-run":
        raw["Config"]["Labels"][synthetic.LABEL] = "retained-step2h"
    elif change == "legacy-volume":
        raw["Mounts"] = [{"Type": "volume", "Name": "tokoai_postgres_data", "Destination": "/data"}]
    elif change == "socket":
        raw["Mounts"] = [{"Type": "bind", "Destination": "/var/run/docker.sock"}]
    elif change == "legacy-bind":
        raw["Mounts"] = [{"Type": "bind", "Source": "/var/lib/docker/volumes/tokoai_postgres_data/_data", "Destination": "/data"}]
    elif change == "published-port":
        raw["HostConfig"]["PortBindings"] = {"5432/tcp": [{"HostPort": "5432"}]}
    elif change == "privileged":
        raw["HostConfig"]["Privileged"] = True
    else:
        raw["HostConfig"]["RestartPolicy"]["Name"] = "always"
    class Docker:
        def inspect(self, _):
            return copy.deepcopy(raw)
    with pytest.raises(AssertionError):
        synthetic.owned(Docker(), state, "unsafe-resource")


def test_synthetic_python_guard_blocks_external_names_and_numeric_addresses():
    env = {**os.environ, "TOKOAI_CI_NETWORK": "1", "TOKOAI_CI_PG_IP": "127.0.0.1", "PYTHONPATH": str(ROOT / "scripts/ci")}
    script = """import socket,sitecustomize
assert sitecustomize.INSTALLED
for call in [lambda:socket.getaddrinfo('provider.invalid',443),lambda:socket.socket().connect(('198.51.100.4',443))]:
 try:call()
 except PermissionError:pass
 else:raise AssertionError('External access was not blocked')
assert socket.getaddrinfo('127.0.0.1',5432)
"""
    run = subprocess.run([sys.executable, "-c", script], env=env, capture_output=True)
    assert run.returncode == 0, "Synthetic external-network boundary failed"


@pytest.mark.parametrize("change", [None, "public-network", "redis-port", "application-port", "external-volume", "restart", "redis-root", "redis-autoload", "redis-write-root", "redis-caps"])
def test_compose_policy_rejects_exposure_and_retained_resources(change):
    prefix = "tokoai-ci-compose-" + "a" * 32
    config = {"name": prefix, "networks": {"default": {"internal": True}}, "volumes": {"data": {"name": prefix + "_data"}}, "services": {}}
    for role in ("postgres", "redis", "backend", "worker", "frontend"):
        config["services"][role] = {"restart": "no", "networks": {"default": {}}, "environment": {"APP_ENV": "test", "TOKOAI_SYNTHETIC_ONLY": "1"}}
    config["services"]["redis"].update(user="999:1000", entrypoint=["redis-server"], command=["/etc/redis/redis.conf"], read_only=True, cap_drop=["ALL"])
    if change == "public-network":
        config["networks"]["default"]["internal"] = False
    elif change == "redis-port":
        config["services"]["redis"]["ports"] = [{"host_ip": "127.0.0.1", "target": 6379}]
    elif change == "application-port":
        config["services"]["backend"]["ports"] = [{"host_ip": "127.0.0.1", "target": 8000}]
    elif change == "external-volume":
        config["volumes"]["data"] = {"name": "tokoai_postgres_data", "external": True}
    elif change == "restart":
        config["services"]["postgres"]["restart"] = "always"
    elif change == "redis-root":
        config["services"]["redis"]["user"] = "0"
    elif change == "redis-autoload":
        config["services"]["redis"]["entrypoint"] = ["docker-entrypoint.sh"]
    elif change == "redis-write-root":
        config["services"]["redis"]["read_only"] = False
    elif change == "redis-caps":
        config["services"]["redis"]["cap_drop"] = []
    if change:
        with pytest.raises(AssertionError):
            module("compose_policy").validate(config)
    else:
        module("compose_policy").validate(config)


@pytest.mark.parametrize("severity,secret,blocked", [("HIGH", False, True), ("CRITICAL", False, True), ("LOW", True, True), ("MEDIUM", False, False)])
def test_image_gate_fails_high_critical_or_secrets_without_hiding_unfixed(monkeypatch, severity, secret, blocked):
    monkeypatch.syspath_prepend(str(ROOT / "scripts/ci"))
    report = {"Results": [{"Vulnerabilities": [{"Severity": severity}], "Secrets": [{}] if secret else []}]}
    result = module("image_scan").summarize(report)
    assert result["blocked"] is blocked
    assert result["vulnerabilities"][severity] == 1
