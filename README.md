# ImageStudio Alignment

Detect a grid of dots in a screenshot and drag the blue ImageStudio circles onto their targets.

## Install

Requires Node.js and Python 3.11–3.13 (pyautogui does not support 3.14 yet).

```bash
npm install -g github:random-guy-05/image-studio-alignment
image-studio init
```

The first run installs Python dependencies in a virtual environment. Set `IMAGE_STUDIO_PYTHON` to select an interpreter. On macOS, grant your terminal Accessibility and, if requested, Input Monitoring.

## Align the grid

1. Show the full grid on the primary display and hide the blue circles.
2. Save an uncropped screenshot as `screenshots/dots.png`. Restore the circles.
3. Run `image-studio run`. Confirm the grid size (default 10 × 24) and inspect the overlay before allowing the pointer to move.

Keep window position and scaling fixed. The screenshot and overlay stay on disk. Check them for identifying details before sharing.

If the window moves or scaling changes, repeat the screenshot and detection steps. Press Ctrl+C to stop. Resume with `image-studio prepare --resume` followed by `image-studio align`.

## Check alignment

`image-studio verify` reports errors without moving the pointer. `image-studio complete` retries flagged pairs. Both default to five pixels. Use the same `--tolerance` value for alignment and verification.

## Generated files

| File | Contents |
|---|---|
| `screenshots/detected_overlay.png` | Detected targets drawn over the screenshot. Check it before aligning. |
| `predicted_positions.json` | All target coordinates |
| `targets.json` | Current outline-to-target pairs |
| `verification.json` | Aligned, misaligned, missing and overlapping outlines |

## Tests

With NumPy, SciPy and OpenCV installed, run `python3 -m unittest discover -s tests` to check the CLI, grid detection and pointer safeguards without controlling the mouse.
