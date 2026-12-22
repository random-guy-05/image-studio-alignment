"""Exercise pointer safeguards without opening a window or moving the mouse."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
with patch.dict(sys.modules, {"pyautogui": Mock()}):
    import align
    import platform_utils as desktop


class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "bounds": [0, 0, 500, 400],
            "rectangle": [20, 20, 480, 380],
            "pairs": [{"dot": [60, 70], "spot": [100, 120]}],
        }

    def test_scale_uses_display_instead_of_resolution_thresholds(self):
        image = Mock(shape=(2160, 3840, 3))
        self.assertEqual(desktop.display_scale(image, (3840, 2160)), (1, 1))
        self.assertEqual(desktop.display_scale(image, (1920, 1080)), (2, 2))
        with self.assertRaises(ValueError):
            desktop.display_scale(image, (1440, 900))

    def test_resolution_change_at_same_scale_requires_redetection(self):
        image = Mock(shape=(1080, 1920, 3))
        with self.assertRaisesRegex(ValueError, "dimensions"):
            desktop.check_capture(image, {"image_size": [3840, 2160], "scale": [1, 1]})

    def test_rejects_entire_batch_before_clicking(self):
        self.data["pairs"].append({"dot": [600, 60], "spot": [100, 100]})
        with self.assertRaises(SystemExit):
            align.check_targets(self.data)

    def test_invalid_tolerance_stops_before_window_activation(self):
        with patch.object(align, "activate_window") as activate, patch("sys.stderr"):
            for value in ("nan", "inf", "-1"):
                with patch.object(sys, "argv", ["align", "--tolerance", value]):
                    with self.assertRaises(SystemExit) as error:
                        align.main()
                    self.assertEqual(error.exception.code, 2)
            activate.assert_not_called()

    def test_unavailable_or_moved_window_never_moves_mouse(self):
        with patch.object(align, "activate_window"), patch.object(
            align, "get_largest_window", side_effect=[RuntimeError(), (1, 1, 500, 400)]
        ), patch.object(align, "select_and_drag") as drag, patch.object(
            sys, "argv", ["align"]
        ):
            for error in (RuntimeError, SystemExit):
                with patch("builtins.open", mock_open(read_data=json.dumps(self.data))):
                    with self.assertRaises(error):
                        align.main()
            drag.assert_not_called()

    def test_windows_activates_largest_matching_window(self):
        small = Mock(title="ImageStudio", width=50, height=100)
        main = Mock(title="ImageStudio", width=500, height=400, left=0, top=0)
        windows = Mock()
        windows.getAllWindows.return_value = [small, main]
        with patch.dict(sys.modules, {"pygetwindow": windows}), patch.object(
            desktop.platform, "system", return_value="Windows"
        ), patch.object(desktop.time, "sleep"):
            desktop.activate_window("ImageStudio")
            self.assertEqual(desktop.get_largest_window("ImageStudio"), (0, 0, 500, 400))
        small.activate.assert_not_called()
        main.activate.assert_called_once()
