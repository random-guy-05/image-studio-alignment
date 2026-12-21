"""Estimate grid coordinates from the detected spots and projection peaks."""
import numpy as np


def fit_grid(anchors, row_y, column_x):
    rows = []
    slopes = []
    for cy in row_y:
        points = [(x, y) for x, y, *_ in anchors if abs(y - cy) <= 10]
        line = None
        if len(points) >= 5:
            x, y = np.asarray(points, dtype=float).T
            line = np.polyfit(x, y, 1)
            slopes.append(line[0])
        rows.append((cy, points, line))

    # Sparse rows inherit the tilt of the better sampled rows.
    default_slope = float(np.median(slopes)) if slopes else 0.0
    positions = []
    for cy, points, line in rows:
        residuals = []
        for bx, _ in points:
            nearest = min(column_x, key=lambda x: abs(x - bx))
            if abs(nearest - bx) <= 12:
                residuals.append(bx - nearest)
        offset = round(float(np.median(residuals))) if residuals else 0
        columns = [x + offset for x in column_x]
        if line is None:
            slope = default_slope
            intercept = float(cy) - slope * float(np.median(columns))
        else:
            slope, intercept = line
        positions.extend((x, int(round(intercept + slope * x))) for x in columns)
    return positions
