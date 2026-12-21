"""Pair visible outlines with the predicted grid positions."""

import json
import math
import sys

import numpy as np

from outline_matching import grid_centers, match_centers
from platform_utils import (
    activate_window,
    capture_fullscreen,
    check_capture,
    get_largest_window,
)

PREDICTED_PATH = "predicted_positions.json"
TARGETS_PATH = "targets.json"
BLUE_COUNT_TOLERANCE = 5


def main():
    with open(PREDICTED_PATH) as f:
        prediction = json.load(f)

    positions = [tuple(point) for point in prediction["positions"]]
    scale = prediction.get("scale", [1.0, 1.0])
    pixel_positions = [(round(x * scale[0]), round(y * scale[1])) for x, y in positions]
    bounds = get_largest_window()
    expected_blue_count = len(prediction.get("rows", [])) * len(
        prediction.get("columns", [])
    )

    activate_window()
    image = capture_fullscreen()
    scale_x, scale_y = check_capture(image, prediction)
    blues = grid_centers(image, prediction["rectangle"], scale, (scale_x, scale_y))
    if not blues:
        raise RuntimeError("No blue outlines detected inside the grid")
    resume = "--resume" in sys.argv
    if not resume and abs(len(blues) - expected_blue_count) > BLUE_COUNT_TOLERANCE:
        raise RuntimeError(
            f"Expected {expected_blue_count} +/- {BLUE_COUNT_TOLERANCE} blue outlines, "
            f"detected {len(blues)}; refusing to prepare drags"
        )
    if resume and len(blues) > expected_blue_count:
        raise RuntimeError(
            f"Resume detected {len(blues)} blue outlines; refusing more than {expected_blue_count}"
        )
    if len(blues) > len(positions):
        raise RuntimeError(
            f"Detected {len(blues)} blue outlines but only {len(positions)} targets exist"
        )

    pairs = []
    for row, col, _ in match_centers(blues, pixel_positions):
        bx, by = blues[row]
        pairs.append(
            {
                "dot": [round(bx / scale_x), round(by / scale_y)],
                "spot": list(positions[col]),
            }
        )
    pairs.sort(key=lambda pair: (pair["spot"][1], pair["spot"][0]))

    output = {
        "bounds": list(bounds),
        "rectangle": prediction["rectangle"],
        "pairs": pairs,
        "extras": [],
        "predicted_position_count": len(positions),
    }
    with open(TARGETS_PATH, "w") as f:
        json.dump(output, f, indent=2)

    distances = [
        math.hypot(p["dot"][0] - p["spot"][0], p["dot"][1] - p["spot"][1])
        for p in pairs
    ]
    print(f"Predicted target positions: {len(positions)}")
    print(f"Blue outlines: {len(blues)}")
    print(f"Pairs written: {len(pairs)}")
    print(
        f"Initial pairing distance: median={np.median(distances):.1f}px max={max(distances):.1f}px"
    )
    print(f"Saved: {TARGETS_PATH}")


if __name__ == "__main__":
    main()
