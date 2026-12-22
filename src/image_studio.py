#!/usr/bin/env python3
"""Run ImageStudio grid detection, alignment and verification."""
import argparse
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKDIR = Path.cwd()
DEFAULT_TOLERANCE = 5


def run(script, *args):
    command = [sys.executable, str(ROOT / script), *args]
    subprocess.run(command, cwd=WORKDIR, check=True)


def tolerance(value):
    pixels = float(value)
    if not math.isfinite(pixels) or pixels < 0:
        raise argparse.ArgumentTypeError("Use a finite, nonnegative pixel tolerance.")
    return pixels


def add_tolerance(parser):
    parser.add_argument("--tolerance", type=tolerance, default=DEFAULT_TOLERANCE)


def align_grid(pixels):
    run("grid_detect.py")
    try:
        response = input("Proceed with alignment? (y/n) [y]: ").strip().lower()
        if response not in ("", "y", "yes"):
            print("Aborted. Review screenshots/detected_overlay.png")
            return
        if pixels is None:
            pixels = tolerance(input(f"Alignment tolerance in px [{DEFAULT_TOLERANCE}]: ").strip() or DEFAULT_TOLERANCE)
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("Alignment cancelled.") from None
    except (ValueError, argparse.ArgumentTypeError) as error:
        raise SystemExit(f"Invalid tolerance. {error}") from None

    run("prepare_targets.py")
    run("align.py", "--tolerance", str(pixels))
    run("complete_alignment.py", "--tolerance", str(pixels))


def main():
    parser = argparse.ArgumentParser(
        prog="image-studio",
        description="Detect, align, verify, and repair ImageStudio blue outlines.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("detect", help="Detect target centers in the screenshot")
    subparsers.add_parser("init", help="Create a local screenshots workspace")
    subparsers.add_parser("clean", help="Remove generated workspace files")
    workflow = subparsers.add_parser("run", help="Detect, align and verify")
    workflow.add_argument("--tolerance", type=tolerance, help="Pixel tolerance (otherwise prompted)")
    prepare = subparsers.add_parser("prepare", help="Match blue centers to targets")
    prepare.add_argument("--resume", action="store_true", help="Allow fewer visible outlines after a partial run")
    align = subparsers.add_parser("align", help="Drag current blue centers to their targets")
    align.add_argument("--targets", default="targets.json", help="Target JSON file to use")
    verify = subparsers.add_parser("verify", aliases=["status"], help="Check every visible blue center")
    complete = subparsers.add_parser("complete", help="Retry misaligned outlines")
    for command in (align, verify, complete):
        add_tolerance(command)

    args = parser.parse_args()
    if args.command == "init":
        (WORKDIR / "screenshots").mkdir(parents=True, exist_ok=True)
        print(f"Workspace ready: {WORKDIR}")
        print(f"Put the clean full-screen blot screenshot at: {WORKDIR / 'screenshots' / 'dots.png'}")
        return
    if args.command == "clean":
        for f in ["predicted_positions.json", "targets.json", "verification.json",
                  "resume_targets.json", "screenshots/detected_overlay.png"]:
            p = WORKDIR / f
            if p.exists():
                p.unlink()
                print(f"  removed {f}")
        print("Workspace cleaned. screenshots/dots.png preserved.")
        return
    if not (WORKDIR / "screenshots" / "dots.png").exists():
        parser.error(f"No screenshots/dots.png in {WORKDIR}. Run `image-studio init` first.")
    if args.command == "run":
        align_grid(args.tolerance)
    elif args.command == "detect":
        run("grid_detect.py")
    elif args.command == "prepare":
        run("prepare_targets.py", *(["--resume"] if args.resume else []))
    elif args.command == "align":
        run("align.py", "--targets", args.targets, "--tolerance", str(args.tolerance))
    elif args.command in {"verify", "status"}:
        run("verify_alignment.py", "--tolerance", str(args.tolerance))
    elif args.command == "complete":
        run("complete_alignment.py", "--tolerance", str(args.tolerance))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from None
