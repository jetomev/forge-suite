"""hypeForge applets · the window mode: floating or tiling (D-130, Javier, 2026-12-07), shared.

One file holds the choice, so everything that switches it (the bar's button, themeForge's Look page,
`hypeforge-layout float|tile|toggle`) and everything that obeys it (the Window mode watcher, Window
Placement) reads the same answer. It lives in the settings folder, so it stays across restarts.
No file yet = floating, KognogOS's default since 2026-12-07 ("I would really like to have floating
windows to accommodate to my liking").

Python standard library only.
"""

import os
import tomllib
from pathlib import Path

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "hypeforge/applets/layout.toml"
MODES = ("floating", "tiling")
DEFAULT = "floating"

HEADER = """\
# hypeForge · window mode (Javier, 2026-12-07): how new windows open.
#   floating = each new window opens on its own, above the others, centred; drag it where you like
#   tiling   = each new window takes the next free spot (Window Placement's order)
# Switched by the bar's button, themeForge's Look page, or `hypeforge-layout float|tile|toggle`.
"""


def mode(path: Path = CONFIG) -> str:
    """The mode on file: "floating" or "tiling". A missing or broken file reads as the default."""
    try:
        with open(path, "rb") as f:
            value = tomllib.load(f).get("mode", DEFAULT)
    except (OSError, tomllib.TOMLDecodeError):
        return DEFAULT
    return value if value in MODES else DEFAULT


def set_mode(value: str, path: Path = CONFIG) -> None:
    """Write the mode, through a temporary copy so a reader never sees half of it. Only the
    `mode = …` line changes: windowForge's floating options in the same file stay (windowForge D-1)."""
    if value not in MODES:
        raise ValueError(f"mode must be one of {MODES}, not {value!r}")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        text = path.read_text()
        tomllib.loads(text)
    except (OSError, tomllib.TOMLDecodeError):
        text = HEADER
    lines = text.splitlines()
    new = f'mode = "{value}"'
    at = [i for i, ln in enumerate(lines) if ln.split("=")[0].strip() == "mode" and not ln.lstrip().startswith("#")]
    if at:
        lines[at[0]] = new
    else:
        first = next((i for i, ln in enumerate(lines) if ln.strip() and not ln.lstrip().startswith("#")), len(lines))
        lines[first:first] = ["", new, ""] if first == len(lines) else [new, ""]
    tmp = path.with_suffix(".toml.tmp")
    tmp.write_text("\n".join(lines).rstrip("\n") + "\n")
    tmp.replace(path)


# ---- the floating options, set on windowForge's Floating page (windowForge D-1, 2026-12-08) ----------

OPTIONS = {"step": 32, "snap": True}   # today's behaviour, when the file says nothing
# (no tuck-away option: the floating mode never tucks, windowForge D-3)


def options(path: Path | None = None) -> dict:
    """step (px between new floating windows), snap (Win + arrows). Bad or missing values read as
    today's behaviour."""
    out = dict(OPTIONS)
    try:
        with open(path or CONFIG, "rb") as f:
            data = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError):
        return out
    if isinstance(data.get("step"), int) and 8 <= data["step"] <= 200:
        out["step"] = data["step"]
    if isinstance(data.get("snap"), bool):
        out["snap"] = data["snap"]
    return out
