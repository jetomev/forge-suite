#!/usr/bin/env python3
"""Pictures of every windowForge page, at 100 × 30. Driven in memory with live=False on made-up settings: nothing is
written, switched or reloaded. Drawn by Chrome, not rsvg-convert: that one ignores the width of each piece of text and
bends the boxes. Needs google-chrome-stable.

    python3 scripts/make-screenshots.py [OUT_DIR]      default: docs/screenshots
"""
import asyncio
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT.parent / "forgekit")]
from windowforge.app import WindowForgeApp  # noqa: E402
from windowforge.settings import WHOLE, Placement, Windows  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/screenshots"
OUT.mkdir(parents=True, exist_ok=True)
os.environ["USER"] = "you"                  # the name shown at the top right
ORDER = [(1, WHOLE), (1, "top-right"), (2, WHOLE), (2, "top-right"), (3, WHOLE), (3, "top-right")]


async def shots(tmp: Path) -> None:
    app = WindowForgeApp(Windows(mode="tiling"), Placement(screens=["DP-3", "DP-2", "DP-1"], order=list(ORDER)), live=False)
    async with app.run_test(size=(100, 30)) as pilot:
        async def shot(name: str) -> None:
            await pilot.pause(0.6)
            svg = tmp / f"{name}.svg"
            app.save_screenshot(str(svg))
            w, h = (float(n) for n in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg.read_text()).groups())
            page = tmp / f"{name}.html"
            page.write_text(f'<body style="margin:0;background:#1e1e2e"><img src="{svg.name}" style="width:1200px;display:block">')
            subprocess.run(["google-chrome-stable", "--headless", "--disable-gpu", f"--user-data-dir={tmp}/chrome",
                            f"--window-size=1200,{round(1200 * h / w)}", f"--screenshot={OUT / name}.png",
                            page.as_uri()], check=True, capture_output=True, timeout=60)
            print("  ", OUT / f"{name}.png")

        await shot("mode")
        await pilot.press("2")
        await shot("floating")
        await pilot.press("escape", "3")
        await shot("tiling")
        await pilot.click("#wf-spot-0")
        await shot("tiling-changed")
        await pilot.press("f10")
        await shot("save")


with tempfile.TemporaryDirectory() as d:
    asyncio.run(shots(Path(d)))
