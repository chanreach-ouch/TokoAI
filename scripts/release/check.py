"""Required preparation checks and a separately explicit fail-closed GO gate."""

import argparse
import json

from scripts.release import blockers, manifest


def assess(register, release_manifest):
    reasons = [
        entry["id"] for entry in register["entries"] if entry["status"] != "PASS"
    ]
    if release_manifest["status"] != "REVIEWED-GO":
        reasons.append("artifact-and-approval-attestation")
    return {
        "decision": "NO-GO" if reasons else "GO",
        "blocking_ids": reasons,
        "synthetic_evidence_closes_external_gates": False,
        "deployment_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-go", action="store_true")
    args = parser.parse_args()
    root = blockers.ROOT
    try:
        register = json.loads(
            (root / "docs/development/release-blockers.json").read_text(
                encoding="utf-8"
            )
        )
        release = json.loads(
            (root / "docs/development/release-manifest.json").read_text(
                encoding="utf-8"
            )
        )
        blockers.validate(register, root)
        manifest.validate(release, root)
        result = assess(register, release)
        print(json.dumps({"preparation_integrity": "PASS", **result}))
        return int(args.require_go and result["decision"] != "GO")
    except Exception:
        print(
            json.dumps(
                {
                    "preparation_integrity": "FAIL",
                    "decision": "NO-GO",
                    "detail": "Missing, changed or unsupported release evidence; values withheld",
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
