import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from outline_matching import grid_centers, match_centers


class OutlineMatchingTests(unittest.TestCase):
    def test_competing_outlines_minimize_total_distance(self):
        matches = match_centers([(4, 0), (1, 0)], [(0, 0), (10, 0)])
        self.assertEqual(list(matches), [(0, 1, 6.0), (1, 0, 1.0)])

    def test_missing_outlines_leave_unmatched_targets(self):
        targets = [(1, 1), (5, 5)]
        self.assertEqual(list(match_centers([], targets)), [])
        self.assertEqual(list(match_centers([(5, 5)], targets)), [(0, 1, 0.0)])

    def test_scaled_grid_excludes_boundary_points(self):
        circles = [(20, 40), (21, 41), (100, 60), (50, 80)]
        with patch("outline_matching.detect_blue_centers", return_value=circles):
            centers = grid_centers(None, [10, 20, 50, 40], (2, 2), (2, 2))
        self.assertEqual(centers, [(21, 41)])
