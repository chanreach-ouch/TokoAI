"""Local SIMULATED pilot issue ledger and artifact health; never sends messages."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

ROOT = Path(__file__).resolve().parents[2]


class Issue(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    merchant: Literal["all", "lotus", "mekong", "jasmine", "palm", "river"]
    severity: Literal["P1", "P2", "P3"]
    area: Literal[
        "language", "catalog", "inventory", "auth", "payments", "channels", "operations"
    ]
    summary: str = Field(min_length=1, max_length=240)

    @field_validator("summary")
    @classmethod
    def metadata_only(cls, value):
        if re.search(
            r"https?://|\b(?:bearer|password|access_token|secret_key)\b|@|\d{7,}",
            value,
            re.I,
        ):
            raise ValueError(
                "Use short issue metadata without credentials, identities, URLs or customer messages"
            )
        return value


def read_state(path):
    path = path.resolve()
    if not path.is_relative_to((ROOT / ".venv").resolve()):
        raise ValueError("Private pilot state required")
    state = json.loads(path.read_text(encoding="utf-8"))
    if (
        state.get("batch") != 9
        or not re.fullmatch(r"[0-9a-f]{32}", state.get("run", ""))
        or Path(state["root"]).resolve() != path.parent
    ):
        raise ValueError("Batch9 owned state required")
    return state


def ledger(state):
    path = Path(state["root"]) / "results/support-issues"
    path.mkdir(exist_ok=True)
    return path


def open_issue(state, issue):
    identity = uuid.uuid4().hex
    record = {
        "simulated_only": True,
        "run": state["run"],
        "id": identity,
        "status": "OPEN",
        "created_at": datetime.now(timezone.utc).isoformat(),
        **issue.model_dump(),
    }
    with (ledger(state) / ("issue-" + identity + ".json")).open("x") as stream:
        json.dump(record, stream, indent=2)
    return record


def resolve_issue(state, identity, evidence):
    if not re.fullmatch(r"[0-9a-f]{32}", identity):
        raise ValueError("Invalid issue id")
    previous = json.loads((ledger(state) / ("issue-" + identity + ".json")).read_text())
    if previous["run"] != state["run"]:
        raise ValueError("Issue belongs to another run")
    evidence = evidence.resolve()
    if not evidence.is_file() or not evidence.is_relative_to(
        (ROOT / ".venv").resolve()
    ):
        raise ValueError("Retained synthetic evidence required")
    record = {
        "simulated_only": True,
        "run": state["run"],
        "id": identity,
        "status": "RESOLVED_LOCAL",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "evidence": evidence.relative_to(ROOT).as_posix(),
        "evidence_sha256": hashlib.sha256(evidence.read_bytes()).hexdigest(),
        "release_approval": False,
    }
    with (
        ledger(state) / ("resolution-" + identity + "-" + uuid.uuid4().hex + ".json")
    ).open("x") as stream:
        json.dump(record, stream, indent=2)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("issue")
    for field in ["merchant", "severity", "area", "summary"]:
        create.add_argument("--" + field, required=True)
    close = commands.add_parser("resolve")
    close.add_argument("--id", required=True)
    close.add_argument("--evidence", type=Path, required=True)
    commands.add_parser("health")
    args = parser.parse_args()
    state = read_state(args.state)
    if args.command == "issue":
        value = open_issue(
            state,
            Issue(
                merchant=args.merchant,
                severity=args.severity,
                area=args.area,
                summary=args.summary,
            ),
        )
    elif args.command == "resolve":
        value = resolve_issue(state, args.id, args.evidence)
    else:
        summary = json.loads(
            (Path(state["root"]) / "results/pilot/summary.json").read_text()
        )
        value = {
            "simulated_only": True,
            "run": state["run"],
            "merchants": summary["merchants"],
            "scenario_checks": summary["checks"],
            "quality_checks": summary["quality_checks"],
            "real_pilot": "BLOCKED",
            "issues": len(list(ledger(state).glob("issue-*.json"))),
            "resolutions": len(list(ledger(state).glob("resolution-*.json"))),
        }
    print(json.dumps(value))


if __name__ == "__main__":
    main()
