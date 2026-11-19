"""No-migration infrastructure checks must never select legacy application images."""
import importlib.util
from pathlib import Path
import sys

import pytest


@pytest.fixture
def infra(monkeypatch):
    root = Path(__file__).parents[1]
    monkeypatch.syspath_prepend(str(root / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("infra_only_test", root / "scripts/ci/infra_only.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@pytest.mark.parametrize("case", ["legacy", "missing-label", "privileged-user", "wrong-service", "malformed-project"])
def test_unreviewed_image_is_rejected(infra, case):
    labels = {"com.docker.compose.project": "tokoai-ci-compose-" + "a" * 32, "com.docker.compose.service": "backend"}
    user = "10001:10001"
    if case == "legacy":
        labels["com.docker.compose.project"] = "tokoai"
    elif case == "missing-label":
        labels = {}
    elif case == "privileged-user":
        user = "0"
    elif case == "wrong-service":
        labels["com.docker.compose.service"] = "frontend"
    else:
        labels["com.docker.compose.project"] = "tokoai-ci-compose-not-a-uuid"
    with pytest.raises(RuntimeError):
        infra.reviewed_image({"Config": {"Labels": labels, "User": user}})


def test_labeled_nonroot_candidate_is_allowed(infra):
    infra.reviewed_image({"Config": {"Labels": {"io.tokoai.candidate.batch": "6", "io.tokoai.synthetic.only": "true"}, "User": "10001:10001"}})


@pytest.mark.parametrize("mode,image", [("production", "sha256:" + "a" * 64), ("test", "mutable:latest")])
def test_invalid_mode_or_mutable_image_prevents_any_docker_action(infra, monkeypatch, mode, image):
    monkeypatch.setenv("APP_ENV", mode)
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    monkeypatch.setattr(sys, "argv", ["infra", "--image", image])
    monkeypatch.setattr(infra, "Docker", lambda *a: pytest.fail("Preflight must precede Docker access"))
    with pytest.raises(RuntimeError):
        infra.main()
