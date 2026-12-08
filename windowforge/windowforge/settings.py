"""windowForge's settings: two of hypeForge's applet files, read and written with a backup.

windowForge edits; hypeForge's applets do the work (D-1, like workspaceForge):

  layout.toml     the window mode (hypeForge D-130) and the floating options. The bar's button and
                  `hypeforge-layout float|tile` write the mode into the same file, keeping the options.
  placement.toml  Window Placement (hypeForge D-47, D-50): on or off, which monitor is screen 1, 2, 3,
                  and the fill order: each window's screen and quarter, every screen 2x2 (D-3, D-4).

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
QUARTERS = ("top-left", "top-right", "bottom-left", "bottom-right")
WHOLE = "whole"                                      # a screen's first window: the whole screen (D-4)
OLD_NAMES = {"fill": WHOLE, "right": "top-right", "under-right": "bottom-right"}   # the same places
SPOT_WORDS = {WHOLE: "whole screen", "top-left": "top left", "top-right": "top right",
              "bottom-left": "bottom left", "bottom-right": "bottom right"}
PER_SCREEN = 4

# Javier's order of 2026-10-07 (placement.toml), in quarters: the same places as today. The three
# screens, the right halves of 2 and 3, their bottoms, the main screen split last.
HIS_ORDER = [(1, WHOLE), (2, WHOLE), (3, WHOLE), (2, "top-right"), (3, "top-right"),
             (2, "bottom-right"), (3, "bottom-right"), (1, "top-right"), (1, "bottom-right")]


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
        if isinstance(data.get("snap"), bool):
            w.snap = data["snap"]
        return w

    def to_toml(self) -> str:
        b = lambda x: "true" if x else "false"
        return (LAYOUT_HEADER + f'\nmode = "{self.mode}"\n\n'
                "# Floating windows (windowForge's Floating page).\n"
                "# step: px each new window opens down and to the right of the last (24, 32 or 48)\n"
                f"step = {self.step}\n"
                "# snap: Win + arrows put a floating window on that half of its screen (false: they move the focus)\n"
                f"snap = {b(self.snap)}\n")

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
# Every screen is 2x2 (windowForge D-3, D-4): a screen's first window takes the whole screen;
# the second splits it by where it goes (a top quarter: left | right, a bottom one: top / bottom);
# each later one takes its quarter and pushes the window covering it to the other half.
# Dialogs and floating windows are left alone.
#
# Edited by windowForge (its Tiling page), which reloads Window Placement after saving.
# By hand: edit it, then run `hypeforge-placement reload`.
"""


@dataclass
class Placement:
    enabled: bool = True
    screens: list[str] = field(default_factory=list)      # outputs: screen 1 (the main one), 2, 3…
    order: list[tuple[int, str]] = field(default_factory=lambda: list(HIS_ORDER))   # (screen 1-based, spot)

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

    def problems(self) -> list[str]:
        """What would stop a save, in plain words. Empty = fine."""
        out = []
        if not self.order:
            out.append("the order is empty: at least one window needs a place")
        n = len(self.screens) or 3
        seen: dict[int, list[str]] = {}
        for s, spot in self.order:
            mine = seen.setdefault(s, [])
            if not 1 <= s <= n:
                out.append(f"screen {s} doesn't exist (there are {n})")
            elif not mine and spot != WHOLE:
                out.append(f"screen {s}'s first window takes the whole screen, not the {SPOT_WORDS.get(spot, spot)}")
            elif mine and spot == WHOLE:
                out.append(f"screen {s} has its whole screen twice; later windows take a quarter")
            elif spot in mine and spot != WHOLE:
                out.append(f"screen {s} has the {SPOT_WORDS[spot]} twice")
            elif len(mine) >= PER_SCREEN:
                out.append(f"screen {s} has more than {PER_SCREEN} windows; a screen has 4 quarters")
            mine.append(spot)
        if len(set(self.screens)) != len(self.screens):
            out.append("a monitor is listed twice in Your screens")
        return list(dict.fromkeys(out))

    def to_toml(self) -> str:
        b = "true" if self.enabled else "false"
        screens = ", ".join(f'"{s}"' for s in self.screens)
        rows = []
        for i, (s, spot) in enumerate(self.order, 1):
            name = self.screens[s - 1] if 0 < s <= len(self.screens) else "?"
            rows.append(f'  {{ screen = {s}, spot = "{spot}" }},' + " " * (13 - len(spot)) +
                        f"# window {i} · screen {s} ({name}), {SPOT_WORDS[spot]}")
        return (PLACEMENT_HEADER +
                "\n# false = the applet does nothing and Sway places windows its own way.\n"
                f"enabled = {b}\n\n"
                "# The screens in order, as Sway names them (swaymsg -t get_outputs): the first is screen 1.\n"
                f"screens = [{screens}]\n\n"
                "# The fill order: each window's screen and quarter.\n"
                "order = [\n" + "\n".join(rows) + "\n]\n")

    def save(self, path: Path | None = None, backups: Path = BACKUPS) -> Path | None:
        if self.problems():
            raise ValueError("; ".join(self.problems()))
        path = path or APPLETS / "placement.toml"
        return write_checked(path, self.to_toml(), lambda p: Placement.load(p) == self, backups)


def order_from_file(rows) -> list[tuple[int, str]]:
    """placement.toml's [{screen, spot}] as Placement itself reads them (hypeForge's hfplace.tidy): old
    names as quarters, a screen's first as its whole, a row it could never use dropped. So what
    windowForge shows is what happens."""
    out, seen = [], {}
    for r in rows if isinstance(rows, list) else []:
        try:
            s, spot = int(r["screen"]), str(r["spot"])
        except (KeyError, TypeError, ValueError):
            continue
        spot = OLD_NAMES.get(spot, spot)
        if spot != WHOLE and spot not in QUARTERS:
            continue
        mine = seen.setdefault(s, [])
        if not mine:
            spot = WHOLE
        elif spot == WHOLE or spot in mine or len(mine) >= PER_SCREEN:
            continue
        mine.append(spot)
        out.append((s, spot))
    return out


def changes(before: list[tuple[int, str]], now: list[tuple[int, str]]) -> list[int]:
    """The window numbers (1-based) whose screen or quarter differs."""
    return [i + 1 for i in range(max(len(before), len(now)))
            if (before[i] if i < len(before) else None) != (now[i] if i < len(now) else None)]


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


def tidy_edit(order: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """The order after an edit in the list (move up/down, another screen), made right again: a screen's
    first window takes the whole screen; one that stops being first gets the quarter the new first one
    left, else the first free one. A window that no longer fits (a 5th on a screen) is dropped."""
    out, seen, spare = [], {}, {}
    for s, spot in order:
        mine = seen.setdefault(s, [])
        if not mine:
            if spot != WHOLE:
                spare[s] = spot
            spot = WHOLE
        elif spot == WHOLE or spot in mine:
            free = [q for q in QUARTERS if q not in mine]
            if not free:
                continue
            spot = spare.pop(s) if spare.get(s) in free else free[0]
        elif len(mine) >= PER_SCREEN:
            continue
        mine.append(spot)
        out.append((s, spot))
    return out


def free_quarters(order: list[tuple[int, str]], screen: int, skip: int | None = None) -> list[str]:
    """The quarters of a screen no window of the order takes (leaving out entry `skip`, 0-based)."""
    used = {spot for i, (s, spot) in enumerate(order) if s == screen and i != skip}
    return [q for q in QUARTERS if q not in used]
