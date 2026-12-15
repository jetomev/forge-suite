"""hypeForge applets · the screen the mouse is on (#145).

Javier, 2026-12-13: "this popups should always appear in the monitor where the mouse is standing, because
is where the eyes are locked in most of the time." Our Sway build says where the pointer is (patch 3:
`get_seats` → cursor {x, y}, in the screens' layout). Stock Sway doesn't, and a seat with no mouse has no
real pointer: both answer None, and the caller keeps to the screen Sway has focus on.
"""

from __future__ import annotations

import os

from hfsway import Sway

GET_OUTPUTS, GET_SEATS = 3, 101
POINTER = 1                        # Wayland's seat capability bit for a mouse or touchpad


def under_pointer(outputs: list[dict], seats: list[dict]) -> dict | None:
    """The active output that holds the pointer, or None when Sway doesn't say where it is."""
    for seat in seats or []:
        at = seat.get("cursor")
        if not at or not seat.get("capabilities", 0) & POINTER:
            continue
        for o in outputs:
            r = o.get("rect") or {}
            if o.get("active") and r and 0 <= at["x"] - r["x"] < r["width"] and 0 <= at["y"] - r["y"] < r["height"]:
                return o
    return None


def output_name() -> str | None:
    """The name of the screen a list opens on: the bar clicked (HYPEFORGE_OUTPUT), else the mouse's; None =
    let Sway choose (the focused one)."""
    named = os.environ.get("HYPEFORGE_OUTPUT")
    if named or not os.environ.get("SWAYSOCK"):
        return named or None
    try:
        sway = Sway()
        found = under_pointer(sway.ask(GET_OUTPUTS), sway.ask(GET_SEATS))
    except (OSError, ValueError, KeyError):
        return None
    return found["name"] if found else None
