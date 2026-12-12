"""Local source provenance, not a signature, hosted attestation or image approval."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = [
    "pyproject.toml",
    "uv.lock",
    "requirements.txt",
    "requirements-bootstrap.txt",
    "requirements-tools.txt",
    "Dockerfile.backend",
    "Dockerfile.frontend",
    "Dockerfile.ci",
    "docker-compose.yml",
    "compose.ci.yml",
    "frontend/.nvmrc",
    "frontend/package.json",
    "frontend/package-lock.json",
    "frontend/next.config.mjs",
    ".github/workflows/ci.yml",
    "ops/production.env.example",
    "ops/release/compose.proposed.yml",
    "ops/alerts.yml",
    "ops/alerts.test.yml",
    "ops/tls/nginx.conf.template",
    "docs/development/release-blockers.json",
    "docs/development/release-readiness.md",
    "docs/development/batch10-image-findings.json",
    "docs/operations/deployment-runbook.md",
    "docs/operations/rollback-runbook.md",
    "docs/operations/incident-response.md",
    "docs/operations/merchant-pilot-readiness.md",
    "docs/operations/privacy-and-retention.md",
    "docs/development/batch9-ci-alpine-adoption.patch",
    "docs/development/batch10-ci-alpine-adoption.patch",
    "docs/development/postgres-production-adoption.patch",
    "docs/development/redis-production-adoption.patch",
    "docs/development/alpine-production-adoption.patch",
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(root):
    names = set(REQUIRED)
    for folder, suffixes in [
        ("app", {".py", ".json"}),
        ("alembic", {".py"}),
        ("scripts/release", {".py", ".md"}),
        ("scripts/ci", {".py", ".json", ".mjs", ".cjs"}),
        ("scripts/ops", {".py"}),
        ("frontend/src", {".ts", ".tsx", ".css"}),
        ("tests", {".py"}),
        ("frontend/tests", {".cjs"}),
        ("scripts/pilot", {".py", ".json"}),
    ]:
        names.update(
            p.relative_to(root).as_posix()
            for p in (root / folder).rglob("*")
            if p.is_file() and p.suffix in suffixes and "__pycache__" not in p.parts
        )
    for name in sorted(names):
        path = root / name
        if (
            not path.is_file()
            or any(
                p.is_symlink() for p in [path, *path.parents] if p.is_relative_to(root)
            )
            or not path.resolve().is_relative_to(root.resolve())
        ):
            raise ValueError("Missing or unsafe release source path")
        yield name, sha(path)


def build(root=ROOT):
    return {
        "schema_version": 1,
        "date": "2026-11-21",
        "status": "DRAFT-NO-GO",
        "scope": "Local source hashes only. No signature, hosted CI, registry digest, current image scan or deployment attestation.",
        "source_revision": {
            "owner_managed": True,
            "git_commands": 0,
            "publication_review": "BLOCKED",
        },
        "schema": {
            "head": "20261119_0007",
            "application_model_tables": 22,
            "production_migration": "NOT_AUTHORIZED",
        },
        "source_sha256": dict(inventory(root)),
        "production_images": {
            "status": "BLOCKED",
            "reason": "Historical cached image IDs are not rebuilt current application artifacts. Canonical Compose still has unadopted references; proposals remain unapplied.",
        },
        "hosted_ci": {"status": "BLOCKED"},
        "external_approvals": {"status": "BLOCKED"},
        "deployment_authorized": False,
    }


def validate(manifest, root=ROOT):
    if manifest != build(root):
        raise ValueError(
            "Release manifest drift or unsupported artifact/approval claim"
        )
    return True


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(build(), stream, ensure_ascii=False, indent=2)
