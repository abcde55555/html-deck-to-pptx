#!/usr/bin/env python3
"""Render an HTML slide deck to PNG images using Edge/Chrome headless.

Example:
  python render_html_slides.py index-static.html rendered --slides 10 --url-template 'file:///D:/deck/index-static.html?slide={n}'
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path


def find_browser(explicit: str | None) -> str:
    if explicit:
        return explicit
    candidates = [
        r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
        r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
        r"C:/Program Files/Google/Chrome/Application/chrome.exe",
        r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
        shutil.which("msedge"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chrome"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(candidate)
    raise SystemExit("No Edge/Chrome executable found. Pass --browser explicitly.")


def file_url(path: Path) -> str:
    return path.resolve().as_uri()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("html", help="HTML deck path")
    parser.add_argument("outdir", help="Directory for rendered PNGs")
    parser.add_argument("--slides", type=int, required=True, help="Number of slides to render")
    parser.add_argument("--browser", help="Path to Edge/Chrome executable")
    parser.add_argument("--url-template", help="URL template; use {n} for 1-based slide number")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--budget", type=int, default=2500, help="Virtual time budget in ms")
    args = parser.parse_args()

    html = Path(args.html).resolve()
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    browser = find_browser(args.browser)
    template = args.url_template or f"{file_url(html)}?slide={{n}}"

    for n in range(1, args.slides + 1):
        out = (outdir / f"slide-{n:02d}.png").resolve()
        url = template.format(n=n)
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={args.width},{args.height}",
            f"--virtual-time-budget={args.budget}",
            f"--screenshot={out.as_posix()}",
            url,
        ]
        print(f"render {n}: {url}")
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
