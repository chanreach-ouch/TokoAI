"""Allow an unchanged reviewed app artifact to test a patched Node base, no npm install."""
import json
from pathlib import Path

from runtime_policy import load_state, verify_container


def validate_sources(current, baseline, files):
    for name in files:
        relative = Path(name)
        source, prior = current / relative, baseline / relative
        if (relative.is_absolute() or ".." in relative.parts or source.is_symlink()
                or relative.name.startswith(".env") or not source.resolve().is_relative_to(current.resolve())):
            raise RuntimeError("Unsafe frontend artifact comparison source")
        if name.startswith("tests/"):
            continue  # Test harnesses are not compiled into the runtime artifact.
        if name == ".nvmrc":
            continue  # Runtime pin is deliberately patched, not application code.
        if not prior.is_file():
            raise RuntimeError("Frozen artifact source is incomplete")
        if name in {"package.json", "package-lock.json"}:
            left, right = json.loads(source.read_text()), json.loads(prior.read_text())
            if name == "package.json":
                left.pop("engines", None)
                right.pop("engines", None)
            else:
                left["packages"][""].pop("engines", None)
                right["packages"][""].pop("engines", None)
            if left != right:
                raise RuntimeError("Frozen artifact dependency contract changed")
        elif source.read_bytes() != prior.read_bytes():
            raise RuntimeError("Frozen artifact application source changed")


def source_image(docker, state_path, workspace, files):
    _, state = load_state(state_path, workspace)
    raw = verify_container(docker.inspect(state["frontend"]), state["project"], "frontend", state["secrets"], state["frontend"], state["root"])
    validate_sources(workspace / "frontend", Path(state["root"]) / "context/frontend", files)
    image = json.loads(docker.call("image", "inspect", raw["Image"]))[0]
    label = image["Config"].get("Labels") or {}
    if label.get("com.docker.compose.project") != state["project"] or label.get("com.docker.compose.service") != "frontend":
        raise RuntimeError("Frozen image ownership does not match reviewed state")
    tag = next((t for t in image["RepoTags"] if t == state["project"] + "-frontend:latest"), None)
    if not tag:
        raise RuntimeError("Reviewed local artifact tag is missing")
    return tag + "@" + raw["Image"]
