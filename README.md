# ImageStudio Alignment

Align the blue circles in ImageStudio with their dots. The program detects the grid from a screenshot, previews the matches and moves the mouse to drag each circle into place.

## Install

Requires Node.js and Python 3.11–3.13 (pyautogui does not support 3.14 yet).

```bash
npm install -g github:random-guy-05/image-studio-alignment
image-studio init
```

The first detection or alignment command creates a Python virtual environment inside the package and installs `requirements.txt`.

On macOS, allow Accessibility (and Input Monitoring, if asked) for your terminal so pyautogui can move the mouse. On Windows, run the same commands from PowerShell.

Set `IMAGE_STUDIO_PYTHON` to the path of a supported interpreter if you have several Python installations. Help, initialization and cleanup run without installing automation dependencies.

## Display and privacy

Use an uncropped screenshot of the primary display. Keep the window and display scaling fixed through verification. If either changes, capture a fresh screenshot and repeat detection and preparation. The alignment step checks all coordinates against the prepared window before moving the pointer.

Preparation and verification process live desktop captures in memory. Your original screenshot and detection overlay remain in the workspace. Check both for identifying details before sharing them.

## One-time setup

1. Open the file in ImageStudio with the full grid visible.
2. Hide the blue outline circles.
3. Take a full-screen screenshot and save it as `screenshots/dots.png`.
4. Show the blue outlines again.

## Usage

```bash
image-studio run
```

The default grid is 10 × 24 with a five-pixel tolerance. Check the overlay before approving any movement. To change the tolerance for the entire run, use `image-studio run --tolerance 2.5`.

| Command | What it does |
|---|---|
| `image-studio run` | Detect, prepare, align, verify and repair flagged pairs |
| `image-studio detect` | Find the target dot positions in `screenshots/dots.png` |
| `image-studio prepare [--resume]` | Find the blue outlines and pair each with a target |
| `image-studio align` | Drag each outline to its target |
| `image-studio verify` | Report alignment without moving anything |
| `image-studio complete` | Repair only the outlines `verify` flagged |
| `image-studio clean` | Delete generated files (keeps `screenshots/dots.png`) |

Press Ctrl+C to stop at any point. To continue after an interruption, run `image-studio prepare --resume` and then `image-studio align`. Outlines that are already aligned are skipped.

## Checking a run

Run `image-studio verify` to inspect the current alignment without moving the mouse. Use `image-studio complete` to retry flagged pairs. If you set a custom tolerance, pass the same `--tolerance` value to both commands.

## Generated files

| File | Contents |
|---|---|
| `screenshots/detected_overlay.png` | Detected targets drawn over the screenshot. Check it before aligning. |
| `predicted_positions.json` | All target coordinates |
| `targets.json` | Current outline-to-target pairs |
| `verification.json` | Aligned, misaligned, missing and overlapping outlines |

## Tests

With NumPy and OpenCV installed, run `python3 -m unittest discover -s tests` to check the CLI, grid detection and pointer safeguards without controlling the mouse.
