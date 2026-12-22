# ImageStudio Alignment

Align ImageStudio circles with a grid of dots.

## Install

Use Node.js and Python 3.11–3.13.

```bash
npm install -g github:random-guy-05/image-studio-alignment
image-studio init
```

The first run installs Python dependencies in a virtual environment. Set `IMAGE_STUDIO_PYTHON` to select an interpreter. On macOS, grant your terminal Accessibility and, if requested, Input Monitoring.

## Align the grid

1. Show the full grid on the primary display and hide the blue circles.
2. Save an uncropped screenshot as `screenshots/dots.png`. Restore the circles.
3. Run `image-studio run`. Confirm the grid size (default 10 × 24) and inspect the overlay before allowing the pointer to move.

If the window moves or scaling changes, retake the screenshot and rerun detection. Check local screenshots for identifying details before sharing.

Press Ctrl+C to stop. Resume with `image-studio prepare --resume` then `image-studio align`.

## Check alignment

`image-studio verify` checks without moving the pointer. `image-studio complete` retries flagged pairs. Use the same `--tolerance` throughout (default 5 pixels).

`screenshots/detected_overlay.png` shows the grid. `predicted_positions.json` holds target coordinates, `targets.json` the current pairs and `verification.json` the alignment results.

## Tests

With NumPy, SciPy and OpenCV installed, `python3 -m unittest discover -s tests` runs without moving the mouse.
