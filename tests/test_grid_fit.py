import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from grid_fit import fit_grid


class GridTests(unittest.TestCase):
    def test_sparse_row_inherits_slope_and_keeps_its_own_offset(self):
        columns = [10, 30, 50, 70, 90]
        anchors = [(x, 50 + i - 2, 1) for i, x in enumerate(columns)]
        anchors.append((53, 100, 1))
        grid = fit_grid(anchors, [50, 100], columns)
        self.assertEqual(grid[5:], [(13, 98), (33, 99), (53, 100), (73, 101), (93, 102)])

    def test_unanchored_rows_keep_projection_peaks(self):
        self.assertEqual(fit_grid([], [20, 40], [10, 30]), [(10, 20), (30, 20), (10, 40), (30, 40)])
