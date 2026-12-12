"""Fail closed on workflow permission, action-ref, execution or data-output drift."""
from pathlib import Path
import re
import yaml

ROOT = Path(__file__).resolve().parents[2]
ALLOWED_ACTIONS = {
    "actions/checkout": "d23441a48e516b6c34aea4fa41551a30e30af803",
    "actions/setup-python": "ece7cb06caefa5fff74198d8649806c4678c61a1",
    "actions/setup-node": "249970729cb0ef3589644e2896645e5dc5ba9c38",
}


def validate(document):
    # Preserve 'on' instead of YAML 1.1's Boolean key.
    workflow = yaml.load(document, Loader=yaml.BaseLoader)
    assert set(workflow["on"]) == {"push", "pull_request"}, "Unsafe workflow trigger"
    assert workflow["permissions"] == {"contents": "read"}, "Token must be contents-read only"
    assert not re.search(r"secrets\s*\.|pull_request_target|workflow_run|self-hosted|id-token|upload-artifact|docker/login-action", document), "Forbidden privileged or secret-bearing workflow"
    assert set(workflow["on"]["push"]["branches"]) == {"main", "feature/v7-development", "feature/batch-7-development"}
    for job in workflow["jobs"].values():
        assert not any(key in job for key in ("environment", "services", "container", "permissions", "continue-on-error")), "Unsafe job context"
        assert "timeout-minutes" in job
        for step in job["steps"]:
            assert "continue-on-error" not in step
            if "uses" in step:
                action, ref = step["uses"].split("@")
                assert re.fullmatch(r"[0-9a-f]{40}", ref) and ALLOWED_ACTIONS.get(action) == ref, "Unreviewed action pin"
                if action == "actions/checkout":
                    assert step.get("with", {}).get("persist-credentials") == "false", "Checkout credentials must not persist"
                if action == "actions/setup-node":
                    assert step.get("with", {}).get("package-manager-cache") == "false", "Automatic cross-PR caching must stay disabled"
    assert any(step.get("run") == "python scripts/ci/synthetic.py" for step in workflow["jobs"]["test-backend"]["steps"]), "Backend must use shared isolated harness"
    assert any(step.get("run") == "sh scripts/compose_rehearsal.sh --scan" for step in workflow["jobs"]["disposable-compose"]["steps"]), "Runtime and image security gates must remain required"
    assert any(step.get("run") == "python -m scripts.release.check --require-go" for step in workflow["jobs"]["release-approval-gate"]["steps"]), "Mandatory release approval gate must not become advisory"
    return workflow


if __name__ == "__main__":
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        validate(path.read_text())
    print("Workflow policy: pinned actions, least privilege, synthetic harness, no secrets/deployments/uploads")
