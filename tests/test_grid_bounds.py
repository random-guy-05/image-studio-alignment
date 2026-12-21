import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from grid_bounds import long_runs, find_grid_bounds


class GridBoundsTests(unittest.TestCase):
    def test_runs_at_both_edges(self):
        row = np.array([[True, True, False, True, True, True]])
        self.assertEqual(long_runs(row, 2).tolist(), [[False] * 3 + [True] * 3])

    def test_no_frame_or_partial_frame(self):
        hsv = np.zeros((500, 700, 3), dtype=np.uint8)
        self.assertIsNone(find_grid_bounds(hsv))
        hsv[120, :] = (110, 255, 255)
        self.assertIsNone(find_grid_bounds(hsv))

    def test_frame_is_in_screen_coordinates(self):
        for scale in (1, 2):
            hsv = np.zeros((500 * scale, 700 * scale, 3), dtype=np.uint8)
            frame = hsv[120 * scale:350 * scale + 1, 150 * scale:550 * scale + 1]
            frame[[0, -1], :] = frame[:, [0, -1]] = (110, 255, 255)
            self.assertEqual(find_grid_bounds(hsv, scale, scale), (150, 120, 550, 350))
