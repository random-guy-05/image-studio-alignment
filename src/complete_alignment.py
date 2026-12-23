#!/usr/bin/env python3
"""Use verifier output to align only centers that still need correction."""

import argparse
import json

from image_studio import add_tolerance, run
from verify_alignment import exit_status, verify

RESUME_TARGETS = "resume_targets.json"


def main():
    parser = argparse.ArgumentParser()
    add_tolerance(parser)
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
    run("align.py", "--targets", RESUME_TARGETS, "--tolerance", str(args.tolerance))
    return verify(args.tolerance)


if __name__ == "__main__":
    raise SystemExit(exit_status(main()))
