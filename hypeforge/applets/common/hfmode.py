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
    """Write the mode (whole file, through a temporary copy, so a reader never sees half of it)."""
    if value not in MODES:
        raise ValueError(f"mode must be one of {MODES}, not {value!r}")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".toml.tmp")
    tmp.write_text(f'{HEADER}\nmode = "{value}"\n')
    tmp.replace(path)
