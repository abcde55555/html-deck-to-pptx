#!/usr/bin/env python3
"""Build a PPTX from full-slide PNG screenshots using officecli.

Example:
  python build_screenshot_pptx.py rendered output-screenshot.pptx --slides 10
"""
from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


def run(args: list[str]) -> None:
    env = os.environ.copy()
    env["MSYS_NO_PATHCONV"] = "1"
    subprocess.run(args, check=True, env=env)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("images", help="Directory containing slide-01.png, slide-02.png, ...")
    parser.add_argument("output", help="Output PPTX path")
    parser.add_argument("--slides", type=int, required=True)
    parser.add_argument("--transition", default="push-left-900")
    parser.add_argument("--width", default="13.333in")
    parser.add_argument("--height", default="7.5in")
    parser.add_argument(
        "--allow-noneditable-screenshot",
        action="store_true",
        help="Required because this creates a PPTX made of full-slide pictures; text and diagrams will not be editable.",
    )
    args = parser.parse_args()

    if not args.allow_noneditable_screenshot:
        raise SystemExit(
            "Refusing to create a screenshot-only PPTX by default. "
            "This output is not editable. Rebuild as native editable/hybrid, "
            "or rerun with --allow-noneditable-screenshot only after the user explicitly accepts that tradeoff."
        )

    images = Path(args.images)
    output = Path(args.output)
    output.unlink(missing_ok=True)

    run(["officecli", "create", str(output)])
    for n in range(1, args.slides + 1):
        img = images / f"slide-{n:02d}.png"
        if not img.exists():
            raise SystemExit(f"Missing image: {img}")
        run(["officecli", "add", str(output), "/", "--type", "slide", "--prop", "layout=blank"])
        run([
            "officecli", "add", str(output), f"/slide[{n}]", "--type", "picture",
            "--prop", f"src={img}",
            "--prop", "x=0",
            "--prop", "y=0",
            "--prop", f"width={args.width}",
            "--prop", f"height={args.height}",
        ])
        run([
            "officecli", "set", str(output), f"/slide[{n}]",
            "--prop", f"transition={args.transition}",
            "--prop", "advanceClick=true",
        ])
    run(["officecli", "close", str(output)])
    run(["officecli", "validate", str(output)])
    print(output)


if __name__ == "__main__":
    main()
