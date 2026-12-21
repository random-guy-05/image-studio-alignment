"""Find intersections of long horizontal and vertical blue lines."""
from collections import defaultdict

import cv2
import numpy as np


def long_runs(mask, minimum):
    """Keep contiguous runs strictly longer than minimum in each row."""
    result = np.zeros_like(mask, dtype=bool)
    for row, pixels in enumerate(mask):
        if not pixels.any():
            continue
        edges = np.flatnonzero(np.diff(pixels, prepend=False, append=False))
        for start, stop in edges.reshape(-1, 2):
            if stop - start > minimum:
                result[row, start:stop] = True
    return result


def find_grid_bounds(hsv, scale_x=1, scale_y=1, margin=0):
    blue = cv2.inRange(hsv, (100, 120, 100), (130, 255, 255)) > 0
    horizontal = long_runs(blue, 200 * scale_x)
    vertical = long_runs(blue.T, 100 * scale_y).T
    height, width = blue.shape
    clusters = defaultdict(list)
    for y, x in zip(*np.nonzero(horizontal & vertical)):
        if margin <= x <= width - margin and margin <= y <= height - margin:
            clusters[x // round(20 * scale_x), y // round(20 * scale_y)].append((x, y))
    if not clusters:
        return None

    centers = np.array([np.mean(points, axis=0) for points in clusters.values()])
    centers /= [scale_x, scale_y]
    # The original screen pass truncates, the full-resolution fallback rounds.
    convert = int if margin else round
    left, top = map(convert, centers.min(axis=0))
    right, bottom = map(convert, centers.max(axis=0))
    if right - left < 100 or bottom - top < 100:
        return None
    return left, top, right, bottom
