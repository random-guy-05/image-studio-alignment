#!/usr/bin/env python3
"""Use verifier output to align only centers that still need correction."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from verify_alignment import verify

RESUME_TARGETS = "resume_targets.json"
ALIGN_SCRIPT = str(Path(__file__).resolve().parent / "align.py")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tolerance", type=float, default=5)
    args = parser.parse_args()
    report = verify(args.tolerance)
    repairs = report["repairs"]
    if not repairs:
        print("Nothing to repair.")
        return report

    with open("targets.json") as f:
        prepared = json.load(f)
    if prepared["bounds"] != report["bounds"]:
        raise SystemExit("Window moved. Run detect and prepare again before repair.")
    output = {
        "bounds": report["bounds"],
        "rectangle": prepared["rectangle"],
        "pairs": [{"dot": item["blue"], "spot": item["target"]} for item in repairs],
        "extras": [],
    }
    with open(RESUME_TARGETS, "w") as f:
        json.dump(output, f, indent=2)
    print(f"Repairing {len(repairs)} centers")
    subprocess.run(
        [
            sys.executable,
            ALIGN_SCRIPT,
            "--targets",
            RESUME_TARGETS,
            "--tolerance",
            str(args.tolerance),
        ],
        check=True,
    )
    return verify(args.tolerance)


if __name__ == "__main__":
    result = main()
    raise SystemExit(1 if result["misaligned_count"] or result["missing_count"] else 0)
