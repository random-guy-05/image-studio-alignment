"""Measure alignment errors in screen coordinates."""

import argparse
import json
import math
from itertools import combinations

from image_studio import add_tolerance
from outline_matching import grid_centers, match_centers
from platform_utils import capture_fullscreen, check_capture, get_largest_window

REPORT_PATH = "verification.json"


def verify(tolerance=10):
    with open("predicted_positions.json") as f:
        prediction = json.load(f)
    targets = [tuple(point) for point in prediction["positions"]]
    if not targets:
        raise ValueError("No targets to verify. Run detect again.")
    scale_x, scale_y = prediction.get("scale", [1.0, 1.0])
    try:
        wx, wy, ww, wh = get_largest_window()
    except Exception as exc:
        raise RuntimeError(
            "Open ImageStudio with the blue outlines visible before verifying"
        ) from exc

    image = capture_fullscreen()
    check_capture(image, prediction)
    scale = (scale_x, scale_y)
    centers = grid_centers(image, prediction["rectangle"], scale, scale)
    blues = [(round(x / scale_x), round(y / scale_y)) for x, y in centers]

    matches = []
    matched_targets = set()
    repairs = []
    for row, col, distance in match_centers(blues, targets):
        match = {
            "blue": list(blues[row]),
            "target": list(targets[col]),
            "distance": round(distance, 2),
            "aligned": distance <= tolerance,
        }
        matches.append(match)
        matched_targets.add(col)
        if not match["aligned"]:
            repairs.append(match)

    missing = [
        list(targets[i]) for i in range(len(targets)) if i not in matched_targets
    ]

    overlaps = []
    for first, second in combinations(matches, 2):
        a, b = first["blue"], second["blue"]
        distance = math.hypot(a[0] - b[0], a[1] - b[1])
        if distance < tolerance * 2:
            overlaps.append({"blue_a": a, "blue_b": b, "distance": round(distance, 2)})

    report = {
        "tolerance": tolerance,
        "target_count": len(targets),
        "blue_count": len(blues),
        "matched_count": len(matches),
        "aligned_count": len(matches) - len(repairs),
        "misaligned_count": len(repairs),
        "missing_count": len(missing),
        "repairs": repairs,
        "missing_targets": missing,
        "overlaps": overlaps,
        "bounds": [wx, wy, ww, wh],
        "matches": matches,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Targets: {len(targets)}")
    print(f"Blue outlines: {len(blues)}")
    print(f"Aligned: {report['aligned_count']}")
    print(f"Misaligned: {report['misaligned_count']}")
    print(f"Missing: {report['missing_count']}")
    if overlaps:
        print(f"Overlaps: {len(overlaps)}")
    print(f"Saved: {REPORT_PATH}")
    return report


def exit_status(report):
    return int(bool(report["misaligned_count"] or report["missing_count"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    add_tolerance(parser)
    args = parser.parse_args()
    raise SystemExit(exit_status(verify(args.tolerance)))
