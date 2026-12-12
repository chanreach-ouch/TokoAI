"""Consolidate protected gates without changing or resolving their source records."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    batch: f"docs/development/batch{batch}-acceptance.json" for batch in range(6, 10)
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_gates(root):
    for batch, name in SOURCES.items():
        doc = json.loads((root / name).read_text(encoding="utf-8-sig"))
        for row in doc.get("gates", doc.get("criteria", [])):
            yield batch, name, row


def build(root=ROOT):
    rows = []
    details = {
        'B6-14': 'Batch10 final read-only metadata differs for original /tokoai_backend: starting NetworkSettings listed tokoai_default; final lists no attached network, and its prior network ID is absent. All prior container/image/volume IDs remain. Agent did not remove networks or operate on this original. Attribution/current network state requires review without automatic recreation, reattachment or startup; preservation gate B10-17 remains BLOCKED.',
        "B6-06": "Includes original PostgreSQL/Redis version, locale/collation, extension, volume, ACL, capacity and independent-copy rollback compatibility; synthetic new services do not prove original compatibility.",
        "B6-10": "Exact production image adoption requires current whole-image/dependency/secret scans, source binding, permissions, migration and rollback review. Clean historical image IDs are not current application images.",
        "B7-07": "Provider app/account eligibility, scopes, reply windows, actual outbound delivery/receipt evidence and separate live-adapter activation approval; TikTok exact official merchant product contract remains unverified.",
        "B7-16": "Approved app/account/domain and HTTPS callbacks, scopes, subscriptions, provider-owned sandbox exchange and routing evidence required for each selected provider.",
        "B8-17": "Approved bounded live Gemini model evaluation, independent held-out Khmer/Romanized cases, native-speaker review and actual latency/token/cost measurement.",
        "B9-18": "Merchant consent/authorization, approved real-data handling, controlled onboarding, support/incident owners and agreed measurable pilot stop criteria.",
    }
    dependencies = {
        "B6-06": ["B6-04", "B6-13"],
        "B6-10": ["B6-04", "B6-06", "B10-R01"],
        "B6-15": ["B6-13"],
        "B6-16": ["B6-15"],
        "B6-25": ["B6-16"],
        "B6-27": [
            "B6-10",
            "B6-13",
            "B6-14",
            "B6-17",
            "B6-18",
            "B6-19",
            "B6-20",
            "B6-25",
            "B6-26",
            "B10-R03",
        ],
        "B7-07": ["B7-16", "B6-17"],
        "B9-18": ["B8-17", "B7-07", "B7-16", "B6-27", "B10-R02", "B10-R03"],
    }
    for batch, source, gate in source_gates(root):
        if gate["status"] == "PASS":
            continue
        name = gate.get("requirement", gate.get("criterion", gate.get("area")))
        unmet = gate.get(
            "remaining_blocker",
            gate.get("known_limitations", gate.get("scope_and_limit", "")),
        )
        action = gate.get(
            "required_next_action",
            gate.get(
                "next_action",
                "Obtain separately approved live evaluation and independently review actual evidence.",
            ),
        )
        rows.append(
            {
                "id": gate["id"],
                "source_batch": batch,
                "source_gate": gate["id"],
                "requirement": name,
                "unmet_requirement": unmet,
                "additional_scope": details.get(gate["id"], ""),
                "severity": "CRITICAL"
                if gate["id"] in {"B6-13", "B6-15", "B6-16", "B9-18"}
                else "HIGH",
                "release_impact": "Mandatory NO-GO; synthetic evidence cannot close this gate.",
                "required_evidence": gate.get("evidence", []),
                "required_completion_evidence": details.get(gate["id"], action),
                "owner_action_or_approval": gate.get("required_approval", action),
                "dependencies": dependencies.get(gate["id"], []),
                "verification_procedure": "Follow the reconciled deployment/rollback/incident/pilot runbooks; verify exact target, independently observed evidence and owner approval. "
                + action,
                "status": gate["status"],
                "safe_next_action": action,
                "source_file": source,
                "source_file_sha256": digest(root / source),
                "original_gate": gate,
            }
        )
    for identity, requirement, deps in [
        (
            "B10-R01",
            "Current source-bound production images, fresh all-severity vulnerability/secret scans and reviewed artifact provenance",
            ["B6-25"],
        ),
        (
            "B10-R02",
            "Approved privacy/retention/deletion/export policy, authorized manual handling and backup deletion limits",
            ["B6-19"],
        ),
        (
            "B10-R03",
            "Accepted named release, security, privacy, support and on-call owners with receiver/escalation/stop-criteria acknowledgement",
            [],
        ),
    ]:
        rows.append(
            {
                "id": identity,
                "source_batch": 10,
                "source_gate": None,
                "requirement": requirement,
                "unmet_requirement": requirement
                + " has not been approved/observed for a real target.",
                "severity": "HIGH",
                "release_impact": "Mandatory NO-GO.",
                "required_evidence": [],
                "required_completion_evidence": "Independently reviewed target-specific observations and recorded owner acceptance; drafts/local receipts alone are insufficient.",
                "owner_action_or_approval": "Explicit target-specific review/approval and accepted operational ownership.",
                "dependencies": deps,
                "verification_procedure": "Use the release-readiness framework and named runbooks; inspect actual evidence, not only report status.",
                "status": "BLOCKED",
                "safe_next_action": "Review the concrete Batch10 package; provide missing approvals/resources in a separately authorized session.",
            }
        )
    return {
        "schema_version": 1,
        "date": "2026-11-21",
        "status": "NO-GO",
        "scope": "Consolidated register; inherited gates remain authoritative and unchanged.",
        "protected_sources": {name: digest(root / name) for name in SOURCES.values()},
        "entries": rows,
        "counts": {
            "inherited_blockers": sum(x["source_batch"] != 10 for x in rows),
            "new_release_blockers": 3,
            "total": len(rows),
        },
        "documented_operational_roles_are_proposals": True,
    }


def validate(register, root=ROOT):
    expected = build(root)
    if register != expected:
        raise ValueError(
            "Blocker register differs from authoritative gates or mandatory release requirements"
        )
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(build(), stream, ensure_ascii=False, indent=2)
