"""Rehearsal bookkeeping must never authorize foreign or stale Docker targets."""
import copy
import importlib.util
import json
from pathlib import Path

import pytest


spec = importlib.util.spec_from_file_location("runtime_policy_test", Path(__file__).parents[1] / "scripts/ci/runtime_policy.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
PROJECT = "tokoai-ci-compose-" + "a" * 32
CID = "b" * 64


def container(role="backend"):
    return {"Id": CID, "Config": {"Labels": {"com.docker.compose.project": PROJECT, "com.docker.compose.service": role}},
            "HostConfig": {"RestartPolicy": {"Name": "no"}, "Privileged": False, "PortBindings": {}},
            "Mounts": [], "State": {"Running": True}}


def test_state_requires_exact_private_root_and_generated_project(tmp_path):
    root = tmp_path / ".venv/fresh-rehearsal"
    secrets = root / "private"
    secrets.mkdir(parents=True)
    path = root / "runtime-state.json"
    state = {"root": str(root), "secrets": str(secrets), "project": PROJECT}
    path.write_text(json.dumps(state))
    assert policy.load_state(path, tmp_path)[1] == state


def test_state_replacement_is_complete(tmp_path):
    path = tmp_path / "runtime-state.json"
    path.write_text('{"previous": true}')
    policy.persist_state(path, {"current": True})
    assert json.loads(path.read_text()) == {"current": True}
    assert not list(tmp_path.glob(".runtime-state-*"))


def test_partial_write_preserves_last_recoverable_state(monkeypatch, tmp_path):
    path = tmp_path / "runtime-state.json"
    previous = '{"previous": true}'
    path.write_text(previous)
    def disk_full(state, stream, **kwargs):
        stream.write('{"partial":')
        raise OSError("fixture disk full")
    monkeypatch.setattr(policy.json, "dump", disk_full)
    with pytest.raises(OSError):
        policy.persist_state(path, {"current": True})
    assert path.read_text() == previous
    assert not list(tmp_path.glob(".runtime-state-*"))


def test_start_requires_existing_local_images_without_acquiring_them():
    config = {"name": PROJECT, "services": {role: {} for role in policy.ROLES}}
    config["services"]["postgres"]["image"] = "fixture-pg@sha256:" + "c" * 64
    calls = []
    class Docker:
        def call(self, *args):
            calls.append(args)
    policy.require_local_images(Docker(), config)
    assert len(calls) == 5
    assert all(c[:2] == ("image", "inspect") for c in calls)
    assert calls[0][2] == config["services"]["postgres"]["image"]
    assert calls[-1][2] == PROJECT + "-frontend"


def test_missing_local_image_blocks_start_without_pull_or_build():
    calls = []
    class Docker:
        def call(self, *args):
            calls.append(args)
            raise RuntimeError("fixture image unavailable")
    with pytest.raises(RuntimeError, match="unavailable"):
        policy.require_local_images(Docker(), {"name": PROJECT, "services": {role: {} for role in policy.ROLES}})
    assert len(calls) == 1 and calls[0][:2] == ("image", "inspect")


@pytest.mark.parametrize("change", ["root-outside", "root-parent", "project-legacy", "project-malformed", "secrets-outside", "secrets-root", "secrets-missing", "wrong-filename"])
def test_state_rejects_unsafe_targets_before_mutation(tmp_path, change):
    root = tmp_path / ".venv/fresh"
    private = root / "private"
    private.mkdir(parents=True)
    state = {"root": str(root), "secrets": str(private), "project": PROJECT}
    path = root / "runtime-state.json"
    if change == "root-outside":
        state["root"] = str(tmp_path / "unrelated")
    elif change == "root-parent":
        state["root"] = str(tmp_path / ".venv")
    elif change == "project-legacy":
        state["project"] = "tokoai"
    elif change == "project-malformed":
        state["project"] = "tokoai-ci-compose-" + "z" * 32
    elif change == "secrets-outside":
        state["secrets"] = str(tmp_path)
    elif change == "secrets-root":
        state["secrets"] = str(root)
    elif change == "secrets-missing":
        state["secrets"] = str(root / "missing")
    else:
        path = root / "other-state.json"
    path.write_text(json.dumps(state))
    with pytest.raises(RuntimeError):
        policy.load_state(path, tmp_path)
    assert json.loads(path.read_text()) == state


@pytest.mark.parametrize("change", ["project", "service", "id", "port", "privileged", "restart", "legacy-volume", "socket", "bind", "writable-secret", "mount-type"])
def test_current_container_rejects_cross_project_and_unsafe_mounts(tmp_path, change):
    raw = container()
    if change in {"project", "service"}:
        raw["Config"]["Labels"]["com.docker.compose." + change] = "tokoai"
    elif change == "id":
        raw["Id"] = "c" * 64
    elif change == "port":
        raw["HostConfig"]["PortBindings"] = {"8000/tcp": [{"HostPort": "8000"}]}
    elif change == "privileged":
        raw["HostConfig"]["Privileged"] = True
    elif change == "restart":
        raw["HostConfig"]["RestartPolicy"]["Name"] = "always"
    else:
        mount = {"Type": "volume", "Name": "tokoai_postgres_data", "Destination": "/data"}
        if change == "socket":
            mount = {"Type": "bind", "Source": "/var/run/docker.sock", "Destination": "/var/run/docker.sock", "RW": False}
        elif change == "bind":
            mount = {"Type": "bind", "Source": str(tmp_path.parent), "Destination": "/run/secrets/file", "RW": False}
        elif change == "writable-secret":
            mount = {"Type": "bind", "Source": str(tmp_path / "file"), "Destination": "/run/secrets/file", "RW": True}
        elif change == "mount-type":
            mount = {"Type": "unknown", "Destination": "/data"}
        raw["Mounts"] = [mount]
    with pytest.raises(RuntimeError):
        policy.verify_container(raw, PROJECT, "backend", tmp_path, CID)


def test_private_readonly_secret_and_new_volume_are_allowed(tmp_path):
    raw = container()
    raw["Mounts"] = [
        {"Type": "volume", "Name": PROJECT + "_private_media", "Destination": "/app/var/media"},
        {"Type": "bind", "Source": str(tmp_path / "file"), "Destination": "/run/secrets/file", "RW": False},
    ]
    assert policy.verify_container(raw, PROJECT, "backend", tmp_path, CID) is raw


@pytest.mark.parametrize("change", [None, "source", "destination", "writable", "service"])
def test_only_exact_private_redis_configuration_bind_is_allowed(tmp_path, change):
    raw = container("redis" if change != "service" else "backend")
    mount = {"Type": "bind", "Source": str(tmp_path / "context/ops/redis.conf"),
             "Destination": "/etc/redis/redis.conf", "RW": False}
    if change == "source":
        mount["Source"] = str(tmp_path / "elsewhere/redis.conf")
    elif change == "destination":
        mount["Destination"] = "/etc/other.conf"
    elif change == "writable":
        mount["RW"] = True
    raw["Mounts"] = [mount]
    if change:
        with pytest.raises(RuntimeError):
            policy.verify_container(raw, PROJECT, "backend" if change == "service" else "redis", tmp_path / "private", CID, tmp_path)
    else:
        assert policy.verify_container(raw, PROJECT, "redis", tmp_path / "private", CID, tmp_path) is raw


def test_missing_service_erases_stale_cached_signal_target(tmp_path):
    state = {"project": PROJECT, "secrets": str(tmp_path), "backend": "c" * 64}
    class Docker:
        def inspect(self, _):
            pytest.fail("Missing service must not inspect a stale cached ID")
    assert policy.current_containers(Docker(), state, lambda _: b"") == {}
    assert "backend" not in state


def test_foreign_later_service_leaves_bookkeeping_unchanged(tmp_path):
    state = {"project": PROJECT, "secrets": str(tmp_path), "backend": "c" * 64}
    before = copy.deepcopy(state)
    class Docker:
        def inspect(self, _):
            return container("postgres")  # Wrong service when lookup reaches redis.
    with pytest.raises(RuntimeError):
        policy.current_containers(Docker(), state, lambda role: CID.encode() if role in {"postgres", "redis"} else b"")
    assert state == before


def test_multiple_service_instances_are_not_ambiguous_signal_targets(tmp_path):
    class Docker:
        def inspect(self, _):
            pytest.fail("Ambiguous IDs must be rejected before inspection")
    with pytest.raises(RuntimeError):
        policy.current_containers(Docker(), {"project": PROJECT, "secrets": str(tmp_path)}, lambda _: (CID + "\n" + "c" * 64).encode())
