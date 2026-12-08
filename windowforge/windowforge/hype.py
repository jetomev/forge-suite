"""windowForge's hands: hypeForge's own commands do the work (D-1, like workspaceForge and themeForge).

  the mode      `hypeforge-layout float|tile`: writes the mode and moves the open windows, so the bar's
                button follows. Without hypeForge, only the file is written (for the next login).
  Placement     `hypeforge-placement reload`: the running applet reads the order again.
  the monitors  `swaymsg -t get_outputs`: which monitors there are, for Your screens.

Python standard library only.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

PLACES = [Path.home() / "Programs/forge-suite/hypeforge", Path("/usr/share/hypeforge")]


def home(places=None) -> Path | None:
    """hypeForge's folder: $WINDOWFORGE_HYPEFORGE, else the repo copy, else the installed one."""
    env = os.environ.get("WINDOWFORGE_HYPEFORGE")
    for p in ([Path(env)] if env else []) + list(places or PLACES):
        if (p / "applets/layout/hypeforge-layout").is_file():
            return p
    return None


class Hands:
    """The three things windowForge asks of hypeForge and Sway. Tests pass a fake `run`."""

    def __init__(self, hypeforge: Path | None = None, run=subprocess.run) -> None:
        self.home = hypeforge if hypeforge is not None else home()
        self.run = run

    def _tool(self, name: str) -> Path | None:
        if not self.home:
            return None
        p = self.home / "applets" / name / f"hypeforge-{name}"
        return p if p.is_file() else None

    def _call(self, args: list[str]) -> tuple[bool, str]:
        try:
            r = self.run(args, capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError) as e:
            return False, str(e)
        if r.returncode:
            words = ((r.stderr or "") + "\n" + (r.stdout or "")).strip().splitlines()
            return False, words[-1] if words else f"it stopped (code {r.returncode})"
        return True, "done"

    def switch_mode(self, mode: str) -> tuple[bool, str]:
        """Through hypeForge's own switch, so the open windows and the bar's button follow."""
        tool = self._tool("layout")
        if not tool:
            return False, "hypeForge's window switch isn't installed"
        return self._call([str(tool), "float" if mode == "floating" else "tile"])

    def reload_placement(self) -> tuple[bool, str]:
        tool = self._tool("placement")
        if not tool:
            return False, "hypeForge's Window Placement isn't installed"
        return self._call([str(tool), "reload"])

    def monitors(self) -> list[str]:
        """The monitors Sway sees, by name (DP-3, HDMI-A-1…). Empty outside Sway."""
        try:
            r = self.run(["swaymsg", "-r", "-t", "get_outputs"], capture_output=True, text=True, timeout=5)
            return [o["name"] for o in json.loads(r.stdout or "[]") if o.get("name")]
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError):
            return []
