"""Small cross-platform helpers for ImageStudio automation."""

import json
import platform
import os
import subprocess
import time

import pyautogui


def get_largest_window(title=None):
    title = title or os.environ.get("IMAGESTUDIO_WINDOW_TITLE", "ImageStudio")
    system = platform.system()
    if system == "Darwin":
        raw = (
            subprocess.check_output(
                [
                    "osascript",
                    "-e",
                    f'tell application "System Events" to tell process {json.dumps(title)} to get position of every window & size of every window',
                ]
            )
            .decode()
            .strip()
        )
        parts = []
        for value in raw.replace("{", "").replace("}", "").split(","):
            try:
                parts.append(int(value.strip()))
            except ValueError:
                parts.append(0)
        count = len(parts) // 4
        windows = []
        for i in range(count):
            x, y = parts[i * 2], parts[i * 2 + 1]
            w, h = parts[count * 2 + i * 2], parts[count * 2 + i * 2 + 1]
            if w and h:
                windows.append((x, y, w, h, w * h))
    elif system == "Windows":
        import pygetwindow

        windows = []
        for window in pygetwindow.getAllWindows():
            if title.lower() in window.title.lower() and window.width and window.height:
                windows.append(
                    (
                        window.left,
                        window.top,
                        window.width,
                        window.height,
                        window.width * window.height,
                    )
                )
    else:
        raise RuntimeError("Window checks require macOS or Windows")
    if not windows:
        raise RuntimeError(f"Could not find an {title} window")
    return max(windows, key=lambda item: item[4])[:4]


def activate_window(title=None):
    title = title or os.environ.get("IMAGESTUDIO_WINDOW_TITLE", "ImageStudio")
    if platform.system() == "Darwin":
        subprocess.run(
            ["osascript", "-e", f"tell application {json.dumps(title)} to activate"],
            check=True,
        )
    elif platform.system() == "Windows":
        import pygetwindow

        windows = [
            window
            for window in pygetwindow.getAllWindows()
            if title.lower() in window.title.lower() and window.width and window.height
        ]
        if not windows:
            raise RuntimeError(f"Could not find an {title} window")
        max(windows, key=lambda w: w.width * w.height).activate()
    time.sleep(0.4)


def capture_fullscreen():
    """Return an OpenCV image without persisting the desktop to a shared path."""
    import cv2
    import numpy as np

    rgb = pyautogui.screenshot().convert("RGB")
    return cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2BGR)


def display_scale(image, screen):
    if image is None:
        raise ValueError("Cannot read screenshot")
    width, height = screen
    sx, sy = image.shape[1] / width, image.shape[0] / height
    if min(sx, sy) < 0.99 or abs(sx - sy) > 0.01:
        raise ValueError(
            "Use a full-screen screenshot from the current primary display"
        )
    return sx, sy


def check_capture(image, prediction):
    size = prediction.get("image_size")
    if size and list(image.shape[1::-1]) != list(size):
        raise ValueError("Display dimensions changed. Capture a new screenshot and run detect again.")
    expected = prediction.get("scale", [1.0, 1.0])
    actual = display_scale(image, pyautogui.size())
    if any(abs(a - b) > 0.01 for a, b in zip(actual, expected)):
        raise ValueError(
            "Display scale changed. Capture a new screenshot and run detect again."
        )
    return actual
