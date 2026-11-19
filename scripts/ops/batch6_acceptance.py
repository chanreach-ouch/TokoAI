"""Offline acceptance validation. Valid paperwork never authorizes deployment."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_TESTED"}
# Mirrors the owner's mandatory acceptance scope. Keep deployment gates even
# when their execution is outside the current authorization.
REQUIREMENTS = {
    "B6-01": "Preserve original data/resources and existing source work",
    "B6-02": "Maintain a projected 30 GiB free disk reserve",
    "B6-03": "Verify exact Redis image provenance and version",
    "B6-04": "Approve Redis 8 licensing for the actual SaaS deployment",
    "B6-05": "Verify restrictive ACL, AOF transaction and ARQ replay recovery",
    "B6-06": "Verify Redis production capacity, permissions and rollback compatibility",
    "B6-07": "Resolve or explicitly review the unsuppressed Redis MEDIUM finding",
    "B6-08": "Verify Alpine native dependencies and migrated application tests",
    "B6-09": "Prepare coordinated Redis, Alpine and paired-client CI proposals",
    "B6-10": "Adopt and verify exact production runtime images after approval",
    "B6-11": "Verify patched PostgreSQL and pgvector compatibility",
    "B6-12": "Verify full-schema synthetic logical backup and restore",
    "B6-13": "Verify encrypted original-data backup, roles, media and isolated restore",
    "B6-14": "Verify targeted network containment and application connectivity",
    "B6-15": "Remediate credentials and invalidate exposed sessions",
    "B6-16": "Approve Git history remediation and safe publication",
    "B6-17": "Verify actual HTTPS, secure browser sessions and certificate renewal",
    "B6-18": "Verify monitoring collectors, probes, safe logs and alert delivery",
    "B6-19": "Verify encrypted off-site retention and key recovery",
    "B6-20": "Verify PITR, timed disaster recovery and approved RPO/RTO",
    "B6-21": "Verify dependency locks, runtime pins and security audits",
    "B6-22": "Verify tenant, payment, inventory, session and worker security",
    "B6-23": "Verify frontend typecheck, lint, tests, build and browser fixtures",
    "B6-24": "Verify pinned least-privilege CI and secret/network isolation",
    "B6-25": "Verify actual hosted CI on the approved source revision",
    "B6-26": "Verify production-like capacity, load, outages and drain/recovery",
    "B6-27": "Verify approved deployment and rollback rehearsal",
}


def require(condition):
    if not condition:
        # Do not echo arbitrary checklist fields, paths or user input.
        raise ValueError("Invalid or unsupported Batch 6 acceptance evidence")


def local_path(root, value):
    require(isinstance(value, str) and value and "\\" not in value)
    path = Path(value)
    require(not path.is_absolute() and not re.match(r"^[A-Za-z]:", value))
    require(".." not in path.parts and ".git" not in path.parts)
    result = root / path
    require(not any(p.is_symlink() for p in [result, *result.parents] if p.is_relative_to(root)))
    require(result.resolve().is_relative_to(root.resolve()) and result.is_file())
    return result


def validate(document, root=ROOT, today=None):
    today = today or datetime.now(timezone(timedelta(hours=7))).date()
    require(isinstance(document, dict) and document.get("schema_version") == 1)
    require(document.get("batch") == 6 and document.get("timezone") == "Asia/Bangkok")
    require(date.fromisoformat(document["evaluated_on"]) <= today)
    require(re.fullmatch(r"[0-9a-f]{40}", document.get("commit_baseline", "")))
    require(document.get("deployment_authorized") is False)
    require(document.get("roadmap_batch7_started") is False)
    gates = document.get("gates")
    require(isinstance(gates, list) and len(gates) == len(REQUIREMENTS))
    require({g.get("id") for g in gates} == set(REQUIREMENTS))
    for gate in gates:
        require(gate.get("mandatory") is True)
        require(gate.get("requirement") == REQUIREMENTS[gate["id"]])
        status = gate.get("status")
        require(status in STATUSES)
        for field in ("remaining_blocker", "required_approval", "next_action"):
            require(isinstance(gate.get(field), str))
        verified = gate.get("last_verification_date")
        if verified is not None:
            require(date.fromisoformat(verified) <= today)
        evidence = gate.get("evidence")
        require(isinstance(evidence, list))
        for item in evidence:
            require(item.get("kind") in {"current", "retained", "proposal", "reference"})
            require(isinstance(item.get("scope"), str) and item["scope"].strip())
            require(date.fromisoformat(item["verified_on"]) <= today)
            path = local_path(root, item.get("path"))
            if "sha256" in item:
                digest = item["sha256"]
                require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest))
                require(hashlib.sha256(path.read_bytes()).hexdigest() == digest)
        if status == "PASS":
            require(verified is not None and not gate["remaining_blocker"])
            qualifying = [e for e in evidence if e["kind"] in {"current", "retained"}]
            require(qualifying and verified == max(e["verified_on"] for e in qualifying))
        else:
            require(gate["remaining_blocker"].strip() and gate["next_action"].strip())
    complete = all(g["status"] == "PASS" for g in gates)
    require(document.get("batch_status") == ("COMPLETE" if complete else "PARTIAL"))
    return {"batch_status": document["batch_status"], "mandatory_gates": len(gates),
            "counts": dict(sorted(Counter(g["status"] for g in gates).items())),
            "release_accepted": complete, "deployment_authorized": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checklist", type=Path, default=ROOT / "docs/development/batch6-acceptance.json")
    parser.add_argument("--validate-only", action="store_true", help="Validate structure/evidence; a partial checklist still exits zero")
    args = parser.parse_args(argv)
    try:
        result = validate(json.loads(args.checklist.read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError, OSError, AttributeError):
        print("Batch 6 checklist invalid; no acceptance granted", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if args.validate_only or result["release_accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
