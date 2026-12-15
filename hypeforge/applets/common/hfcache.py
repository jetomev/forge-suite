"""hypeForge applets · small facts remembered between runs (#145).

Every pop-up is a fresh program, so what it reads from the disk it reads again on each key press. A cache
here is one file in ~/.cache/hypeforge, kept with a `stamp` that says what it was made from; a different
stamp means made again. A missing, broken or unwritable file only costs the time it would have saved.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path


def folder() -> Path:
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "hypeforge"


def load(name: str, stamp: str):
    """What was remembered under this name, or None when there is nothing for this stamp."""
    try:
        kept = json.loads((folder() / f"{name}.json").read_text(encoding="utf-8"))
        return kept["data"] if kept["stamp"] == stamp else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def save(name: str, stamp: str, data) -> None:
    """Written aside and moved in, so another pop-up never reads half a file."""
    aside = None
    try:
        folder().mkdir(parents=True, exist_ok=True)
        fd, aside = tempfile.mkstemp(prefix=f".{name}.", dir=folder())
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"stamp": stamp, "data": data}, f)
        os.replace(aside, folder() / f"{name}.json")
    except OSError:
        if aside:
            Path(aside).unlink(missing_ok=True)
