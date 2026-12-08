"""windowForge's settings: two of hypeForge's applet files, read and written with a backup.

windowForge edits; hypeForge's applets do the work (D-1, like workspaceForge):

  layout.toml     the window mode (hypeForge D-130) and the floating options. The bar's button and
                  `hypeforge-layout float|tile` write the mode into the same file, keeping the options.
  placement.toml  Window Placement (hypeForge D-47, D-50): on or off, which monitor is screen 1, 2, 3,
                  and the fill order. Here the order is a list of screens; the spot follows (D-2).

Python standard library only.
"""

from __future__ import annotations

import os
import shutil
import time
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

APPLETS = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "hypeforge/applets"
BACKUPS = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "windowforge/backups"
KEEP_BACKUPS = 20

MODES = ("floating", "tiling")
STEPS = {"Small": 24, "Medium": 32, "Large": 48}    # px between one new floating window and the next
SPOTS = ("fill", "right", "under-right")             # a screen's 1st, 2nd and 3rd window (Placement's)
SPOT_WORDS = {"fill": "whole screen", "right": "right half", "under-right": "bottom right"}
PER_SCREEN = len(SPOTS)

# Javier's order of 2026-10-07 (placement.toml): the three screens, the right halves of 2 and 3,
# their bottoms, the main screen split last. As screens; the spots follow.
HIS_ORDER = [1, 2, 3, 2, 3, 2, 3, 1, 1]


# ---- the mode and the floating options (layout.toml) -------------------------------------------------

LAYOUT_HEADER = """\
# hypeForge · window mode (Javier, 2026-12-07): how new windows open.
#   floating = each new window opens on its own, above the others; drag it where you like
#   tiling   = each new window takes the next free spot (Window Placement's order)
# Switched by the bar's button, windowForge, or `hypeforge-layout float|tile|toggle`.
"""


@dataclass
class Windows:
    mode: str = "floating"     # hypeForge's default since 2026-12-07
    step: int = 32             # px: each new floating window this far down and right of the last
    snap: bool = True          # Win + arrows put a floating window on half its screen
    tuck: bool = True          # a click on a grid window tucks the floating ones covering it

    @classmethod
    def load(cls, path: Path | None = None) -> "Windows":
        path = path or APPLETS / "layout.toml"
        try:
            data = tomllib.loads(path.read_text())
        except (OSError, tomllib.TOMLDecodeError):
            return cls()
        w = cls()
        if data.get("mode") in MODES:
            w.mode = data["mode"]
        if isinstance(data.get("step"), int) and 8 <= data["step"] <= 200:
            w.step = data["step"]
        for k in ("snap", "tuck"):
            if isinstance(data.get(k), bool):
                setattr(w, k, data[k])
        return w

    def to_toml(self) -> str:
        b = lambda x: "true" if x else "false"
        return (LAYOUT_HEADER + f'\nmode = "{self.mode}"\n\n'
                "# Floating windows (windowForge's Floating page).\n"
                "# step: px each new window opens down and to the right of the last (24, 32 or 48)\n"
                f"step = {self.step}\n"
                "# snap: Win + arrows put a floating window on that half of its screen (false: they move the focus)\n"
                f"snap = {b(self.snap)}\n"
                "# tuck: a click on a window in the grid tucks away the floating ones covering it\n"
                f"tuck = {b(self.tuck)}\n")

    def save(self, path: Path | None = None, backups: Path = BACKUPS) -> Path | None:
        path = path or APPLETS / "layout.toml"
        return write_checked(path, self.to_toml(), lambda p: Windows.load(p) == self, backups)

    def step_name(self) -> str:
        return next((n for n, v in STEPS.items() if v == self.step), f"{self.step} px")


# ---- Window Placement (placement.toml) ---------------------------------------------------------------

PLACEMENT_HEADER = """\
# hypeForge applet 2 · Window Placement (D-47, D-50)
#
# Every new window goes to the next free spot, in this order, in whatever workspace is on
# screen. Once every spot is taken, the next windows go round the same order again as TABS.
# On each screen the spots come in one order: the whole screen ("fill"), the right half
# beside it ("right"), the bottom of the right half ("under-right").
# Dialogs and floating windows are left alone.
#
# Edited by windowForge (its Tiling page), which reloads Window Placement after saving.
# By hand: edit it, then run `hypeforge-placement reload`.
"""


@dataclass
class Placement:
    enabled: bool = True
    screens: list[str] = field(default_factory=list)      # outputs: screen 1 (the main one), 2, 3…
    order: list[int] = field(default_factory=lambda: list(HIS_ORDER))   # screens, 1-based (D-2)

    @classmethod
    def load(cls, path: Path | None = None) -> "Placement":
        path = path or APPLETS / "placement.toml"
        try:
            data = tomllib.loads(path.read_text())
        except (OSError, tomllib.TOMLDecodeError):
            return cls()
        p = cls(enabled=bool(data.get("enabled", True)),
                screens=[str(s) for s in data.get("screens", []) if isinstance(s, str)])
        p.order = order_from_file(data.get("order", []))
        return p

    def spots(self) -> list[tuple[int, str]]:
        """Each window's screen and spot, in order (the spot follows the screen, D-2)."""
        return spots(self.order)

    def problems(self) -> list[str]:
        """What would stop a save, in plain words. Empty = fine."""
        out = []
        if not self.order:
            out.append("the order is empty: at least one window needs a place")
        n = len(self.screens) or 3
        for s in sorted(set(self.order)):
            if not 1 <= s <= n:
                out.append(f"screen {s} doesn't exist (there are {n})")
            if self.order.count(s) > PER_SCREEN:
                out.append(f"screen {s} is listed {self.order.count(s)} times; a screen has {PER_SCREEN} spots")
        if len(set(self.screens)) != len(self.screens):
            out.append("a monitor is listed twice in Your screens")
        return out

    def to_toml(self) -> str:
        b = "true" if self.enabled else "false"
        screens = ", ".join(f'"{s}"' for s in self.screens)
        rows = []
        for i, (s, spot) in enumerate(self.spots(), 1):
            name = self.screens[s - 1] if 0 < s <= len(self.screens) else "?"
            rows.append(f'  {{ screen = {s}, spot = "{spot}" }},' + " " * (12 - len(spot)) +
                        f"# window {i} · screen {s} ({name}), {SPOT_WORDS[spot]}")
        return (PLACEMENT_HEADER +
                "\n# false = the applet does nothing and Sway places windows its own way.\n"
                f"enabled = {b}\n\n"
                "# The screens in order, as Sway names them (swaymsg -t get_outputs): the first is screen 1.\n"
                f"screens = [{screens}]\n\n"
                "# The fill order.\n"
                "order = [\n" + "\n".join(rows) + "\n]\n")

    def save(self, path: Path | None = None, backups: Path = BACKUPS) -> Path | None:
        if self.problems():
            raise ValueError("; ".join(self.problems()))
        path = path or APPLETS / "placement.toml"
        return write_checked(path, self.to_toml(), lambda p: Placement.load(p) == self, backups)


def spots(order: list[int]) -> list[tuple[int, str]]:
    seen: dict[int, int] = {}
    out = []
    for s in order:
        k = seen.get(s, 0)
        seen[s] = k + 1
        out.append((s, SPOTS[min(k, PER_SCREEN - 1)]))
    return out


def order_from_file(rows) -> list[int]:
    """placement.toml's [{screen, spot}] as a list of screens. A row Placement itself would never
    use (a spot out of turn on its screen) is dropped, so what windowForge shows is what happens."""
    out, seen = [], {}
    for r in rows if isinstance(rows, list) else []:
        try:
            s, spot = int(r["screen"]), r["spot"]
        except (KeyError, TypeError, ValueError):
            continue
        if spot in SPOTS and SPOTS.index(spot) == seen.get(s, 0):
            seen[s] = seen.get(s, 0) + 1
            out.append(s)
    return out


def changes(before: list[int], now: list[int]) -> list[int]:
    """The window numbers (1-based) whose screen or spot differs."""
    a, b = spots(before), spots(now)
    return [i + 1 for i in range(max(len(a), len(b)))
            if (a[i] if i < len(a) else None) != (b[i] if i < len(b) else None)]


# ---- writing: a backup first, a temporary copy, and it must read back the same ---------------------------

def write_checked(path: Path, text: str, same, backups: Path = BACKUPS) -> Path | None:
    backup = None
    if path.exists():
        backups.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        backup = backups / f"{path.name}.{stamp}"
        n = 1
        while backup.exists():
            backup = backups / f"{path.name}.{stamp}-{n}"
            n += 1
        shutil.copy2(path, backup)
        for old in sorted(backups.glob(f"{path.name}.*"))[:-KEEP_BACKUPS]:
            old.unlink(missing_ok=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    if not same(tmp):
        tmp.unlink(missing_ok=True)
        raise OSError("the new file did not read back the same; nothing was changed")
    os.replace(tmp, path)
    return backup
