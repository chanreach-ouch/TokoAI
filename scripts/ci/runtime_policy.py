"""Fail-closed ownership checks shared by rehearsal and image scanning."""
import json
from pathlib import Path
import re
import tempfile


ROLES = ("postgres", "redis", "backend", "worker", "frontend")
PROJECT = re.compile(r"tokoai-ci-compose-[0-9a-f]{32}\Z")
CONTAINER_ID = re.compile(r"[0-9a-f]{64}\Z")


def persist_state(path, state):
    """An allocation failure must not truncate the last recoverable state file."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".runtime-state-", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(state, stream, indent=2)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def require_local_images(docker, config):
    """A start/resume must fail instead of implicitly building/pulling images."""
    for role in ROLES:
        service = config["services"][role]
        image = service.get("image") or config["name"] + "-" + role
        docker.call("image", "inspect", image)


def load_state(path, workspace):
    """A state file is bookkeeping, never authority to operate on its cached IDs."""
    path = Path(path).resolve()
    private = (Path(workspace) / ".venv").resolve()
    if not path.is_relative_to(private) or path.name != "runtime-state.json":
        raise RuntimeError("State must be a private runtime-state.json")
    state = json.loads(path.read_text())
    root = Path(state["root"]).resolve()
    secrets = Path(state["secrets"]).resolve()
    if root == private or root != path.parent or not root.is_relative_to(private):
        raise RuntimeError("Unexpected rehearsal root")
    if not PROJECT.fullmatch(state["project"]):
        raise RuntimeError("Unexpected rehearsal project")
    if secrets == root or not secrets.is_relative_to(root) or not secrets.is_dir():
        raise RuntimeError("Secrets must belong to this private rehearsal")
    return path, state


def verify_container(raw, project, role, secrets, expected_id=None, root=None):
    """Verify a current inspection before sending signals or exporting an image."""
    if not PROJECT.fullmatch(project) or role not in ROLES:
        raise RuntimeError("Unexpected rehearsal identity")
    if not CONTAINER_ID.fullmatch(raw["Id"]) or (expected_id and raw["Id"] != expected_id):
        raise RuntimeError("Container identity changed")
    labels = raw["Config"].get("Labels") or {}
    if labels.get("com.docker.compose.project") != project or labels.get("com.docker.compose.service") != role:
        raise RuntimeError("Container ownership mismatch")
    host = raw["HostConfig"]
    if host["RestartPolicy"]["Name"] != "no" or host.get("PortBindings") or host.get("Privileged"):
        raise RuntimeError("Unsafe rehearsal container configuration")
    for mount in raw["Mounts"]:
        if "docker.sock" in mount["Destination"]:
            raise RuntimeError("Unexpected Docker socket")
        if mount["Type"] == "volume":
            if not mount["Name"].startswith(project + "_"):
                raise RuntimeError("Unexpected data volume")
        elif mount["Type"] == "bind":
            # Compose file-backed secrets are read-only binds on Desktop/Linux.
            source = mount["Source"]
            for prefix in ("/run/desktop/mnt/host/", "/host_mnt/"):
                if source.startswith(prefix) and len(source) > len(prefix) + 1:
                    source = source[len(prefix)].upper() + ":/" + source[len(prefix) + 2:]
                    break
            secret = (mount["Destination"].startswith("/run/secrets/")
                      and Path(source).resolve().is_relative_to(Path(secrets).resolve()))
            redis_config = (root is not None and role == "redis"
                            and mount["Destination"] == "/etc/redis/redis.conf"
                            and Path(source).resolve() == (Path(root) / "context/ops/redis.conf").resolve())
            if mount.get("RW", True) or not (secret or redis_config):
                raise RuntimeError("Unexpected host bind")
        else:
            raise RuntimeError("Unexpected mount type")
    return raw


def current_containers(docker, state, lookup):
    """Resolve all roles afresh; missing services must not leave stale signal targets."""
    current = {}
    for role in ROLES:
        cid = lookup(role).decode().strip()
        if not cid:
            continue
        if not CONTAINER_ID.fullmatch(cid):
            raise RuntimeError("Expected one immutable container ID per service")
        current[role] = verify_container(docker.inspect(cid), state["project"], role, state["secrets"], cid, state.get("root"))
    # Check the complete set before changing bookkeeping or signaling anything.
    for role in ROLES:
        state.pop(role, None)
    state.update({role: raw["Id"] for role, raw in current.items()})
    return current
