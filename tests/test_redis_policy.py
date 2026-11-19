"""Service ACL construction must never relax the default or admin boundary."""
import importlib.util
import json
from pathlib import Path

import pytest


def policy():
    spec = importlib.util.spec_from_file_location("redis_policy_test", Path(__file__).parents[1] / "scripts/ci/redis_policy.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@pytest.mark.parametrize("username", ["default", "bad user", "x\non >injected", "", "a" * 33])
def test_acl_refuses_default_or_injected_principal(username):
    with pytest.raises(ValueError):
        policy().app_acl(username, "synthetic" * 8)


def test_service_acl_is_hashed_and_does_not_grant_admin_categories():
    password = "synthetic-only-credential-" * 3
    acl = policy().app_acl("fixture", password)
    assert acl.splitlines()[0] == "user default reset off"
    assert password not in acl and ">" not in acl
    assert "+@all" not in acl and "+@admin" not in acl and "&*" not in acl
    for forbidden in ("+acl", "+config", "+flushdb", "+flushall", "+shutdown", "+module", "+debug", "+client|list"):
        assert forbidden not in acl
    assert "+multi +exec" in acl and "+eval +evalsha" in acl


def test_inspection_principal_is_separate_and_cannot_write_keys():
    acl = policy().operator_acl("synthetic" * 8)
    assert "+acl|getuser" in acl and "+acl|dryrun" in acl
    assert "+set" not in acl and "+@all" not in acl and "+acl|setuser" not in acl


def replay():
    spec = importlib.util.spec_from_file_location("redis_replay_inside_test", Path(__file__).parents[1] / "scripts/ci/redis_replay_inside.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("mutation", ["enabled", "commands", "categories", "keys", "channels"])
def test_effective_default_acl_rejects_every_permission_channel(mutation):
    acl = dict(flags=["off"], commands=[], categories=["-@all"], keys=[], channels=[])
    if mutation == "enabled":
        acl["flags"] = ["on"]
    else:
        acl[mutation] = ["unexpected-access"]
    with pytest.raises(RuntimeError, match="Default ACL"):
        replay().require_default(acl)


def test_redis_py_category_split_and_bulk_denial_are_supported():
    module = replay()
    module.require_default(dict(flags=["off"], commands=[], categories=["-@all"], keys=[], channels=[]))
    module.require_denial("User fixture has no permissions to run the command")
    for unexpected in ["OK", "", None, "unexpected error"]:
        with pytest.raises(RuntimeError):
            module.require_denial(unexpected)


def test_verified_pin_and_mandatory_replay_candidate_agree():
    root = Path(__file__).parents[1]
    pin = json.loads((root / "scripts/ci/pins.json").read_text())["redis"]
    assert pin == policy().FIXED
    assert pin.startswith("redis:8.4.8-alpine@sha256:")


@pytest.mark.parametrize("change", ["root", "legacy", "wrong-tag"])
def test_replay_client_refuses_privileged_or_foreign_images(monkeypatch, change):
    root = Path(__file__).parents[1]
    monkeypatch.syspath_prepend(str(root / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("redis_replay_host_test", root / "scripts/ci/redis_replay.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    raw = {"Config": {"User": "10001:10001", "Labels": {"io.tokoai.ci.run": "a" * 32}}, "RepoTags": ["tokoai-ci-" + "a" * 12 + "-backend:test"]}
    if change == "root":
        raw["Config"]["User"] = "0"
    elif change == "legacy":
        raw["Config"]["Labels"] = {}
    else:
        raw["RepoTags"] = ["tokoai_backend:latest"]
    with pytest.raises(RuntimeError):
        module.reviewed_backend(raw)


@pytest.mark.parametrize("context", [None, "desktop-linux"])
def test_replay_uses_host_default_context_unless_explicit(monkeypatch, context):
    import sys
    from types import SimpleNamespace

    root = Path(__file__).parents[1]
    monkeypatch.syspath_prepend(str(root / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("redis_replay_context_test", root / "scripts/ci/redis_replay.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    monkeypatch.setattr(module.shutil, "disk_usage", lambda _: SimpleNamespace(free=100 * 2**30))
    monkeypatch.setattr(sys, "argv", ["redis_replay.py", "--case", "fixed"] + (["--context", context] if context else []))

    class InspectedContext(Exception):
        pass

    def docker(selected):
        assert selected == context
        raise InspectedContext

    monkeypatch.setattr(module, "Docker", docker)
    with pytest.raises(InspectedContext):
        module.main()
