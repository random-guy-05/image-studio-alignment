"""Move prepared outlines. Full-grid verification runs in verify or complete."""

import argparse
import json
import math
import time

import pyautogui

from platform_utils import activate_window, get_largest_window

# Eliminate pyautogui's default 0.1s pause between every call
# (would otherwise make each drag take 6+s on a 60-step drag)
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True
pyautogui.MINIMUM_DURATION = 0

PIXELS_PER_SECOND = 500
MIN_DRAG = 0.10
CLICK_INTERVAL = 0.08  # faster double-click gap
BEFORE_DRAG_DELAY = 0.20  # intentional pause: after click(s), before drag

CORNER_PAD = 10


def check_targets(data):
    if not data["pairs"]:
        raise SystemExit("No pairs. Run prepare again.")
    wx, wy, width, height = data["bounds"]
    left, top, right, bottom = data["rectangle"]
    for pair in data["pairs"]:
        for key in ("dot", "spot"):
            x, y = pair[key][:2]
            if not (
                wx <= x < wx + width
                and wy <= y < wy + height
                and left <= x <= right
                and top <= y <= bottom
                and pyautogui.onScreen(x, y)
            ):
                raise SystemExit(
                    f"Unsafe {key} position. Run detect and prepare again."
                )


def select_and_drag(dot, spot, rectangle):
    RECT_X1, RECT_Y1, RECT_X2, RECT_Y2 = rectangle
    fx, fy = dot
    tx, ty = spot
    dist = math.hypot(tx - fx, ty - fy)
    duration = max(MIN_DRAG, dist / PIXELS_PER_SECOND)

    # STRICT rectangle check
    if RECT_X1 is not None:
        for name, (x, y) in [("dot", (fx, fy)), ("spot", (tx, ty))]:
            if not (
                RECT_X1 + CORNER_PAD <= x <= RECT_X2 - CORNER_PAD
                and RECT_Y1 + CORNER_PAD <= y <= RECT_Y2 - CORNER_PAD
            ):
                print(
                    f"    SKIP: {name} ({x},{y}) too close to rectangle border",
                    flush=True,
                )
                return False

    pyautogui.moveTo(fx, fy)
    pyautogui.click()
    time.sleep(CLICK_INTERVAL)
    pyautogui.click()

    # only delay requested: after click(s), before drag
    time.sleep(BEFORE_DRAG_DELAY)

    pyautogui.dragTo(tx, ty, duration=duration, button="left", mouseDownUp=True)
    pyautogui.click()

    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--targets", default="targets.json")
    parser.add_argument("--tolerance", type=float, default=5)
    args = parser.parse_args()
    aligned_tolerance = args.tolerance
    with open(args.targets) as f:
        data = json.load(f)
    pairs = data["pairs"]
    check_targets(data)
    activate_window()
    if list(get_largest_window()) != data["bounds"]:
        raise SystemExit("Window moved. Run detect and prepare again.")
    print(f"Aligning {len(pairs)} dots")
    for i, p in enumerate(pairs):
        dot = p["dot"][:2]
        spot = p["spot"][:2]
        t0 = time.time()
        dist = math.hypot(spot[0] - dot[0], spot[1] - dot[1])
        if dist <= aligned_tolerance:
            print(
                f"  pair {i + 1}/{len(pairs)}  dist={dist:.0f}pt  [already aligned]",
                flush=True,
            )
            continue
        ok = select_and_drag(dot, spot, data["rectangle"])
        elapsed = time.time() - t0
        status = "ok" if ok else "skip"
        print(
            f"  pair {i + 1}/{len(pairs)}  dist={dist:.0f}pt  took {elapsed:.1f}s  [{status}]",
            flush=True,
        )

    extras = data.get("extras", [])
    if extras:
        print(
            f"WARNING: {len(extras)} extras in targets.json (should be 0). Skipping.",
            flush=True,
        )

    print("done", flush=True)


if __name__ == "__main__":
    main()
