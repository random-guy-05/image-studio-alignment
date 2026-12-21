"""Detect visible outlines and assign them to distinct grid positions."""

from math import hypot

import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment


def detect_blue_centers(image, scale):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(
        hsv,
        np.array((100, 120, 100)),
        np.array((130, 255, 255)),
    )
    circles = cv2.HoughCircles(
        cv2.GaussianBlur(mask, (5, 5), 1),
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=round(15 * scale),
        param1=80,
        param2=30,
        minRadius=round(6 * scale),
        maxRadius=round(18 * scale),
    )
    if circles is None:
        return []
    return [(round(x), round(y)) for x, y, _ in circles[0]]


def grid_centers(image, rectangle, scale, detection_scale):
    """Return centers inside the saved grid, in screenshot pixels."""
    left, top, right, bottom = rectangle
    sx, sy = scale
    circles = detect_blue_centers(image, sum(detection_scale) / 2)
    return [
        (x, y)
        for x, y in circles
        if round(left * sx) < x < round(right * sx)
        and round(top * sy) < y < round(bottom * sy)
    ]


def match_centers(centers, targets):
    """Minimize total distance. Both lists must use the same coordinate system."""
    if not centers or not targets:
        return
    cost = np.array([[hypot(x - tx, y - ty) for tx, ty in targets] for x, y in centers])
    rows, columns = linear_sum_assignment(cost)
    for row, column in zip(rows, columns):
        yield int(row), int(column), float(cost[row, column])
