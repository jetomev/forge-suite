"""hypeForge applets · app icons already drawn, kept between runs (#145).

Turning an icon file (mostly SVG) into a picture takes a few milliseconds each, and a launcher shows up to
every app's. One file per size, ~/.cache/hypeforge/pictures-<size>.bin, holds the finished pictures: a line
of JSON saying what is where, then the pixels. Each picture is kept with its icon file's time and size, so
a changed icon is drawn again. A missing, broken or unwritable file only costs the time it would have saved.
"""

from __future__ import annotations

import atexit
import json
import os
import tempfile
from pathlib import Path

from gi.repository import GdkPixbuf, GLib

import hfcache

FORM = 1                           # raise it when the file's layout changes


class Pictures:
    def __init__(self, size: int):
        self.size = size
        self.file = hfcache.folder() / f"pictures-{size}.bin"
        self.kept: dict[str, tuple] = {}       # icon file → (its mark, width, height, rowstride, alpha, pixels)
        self.drawn = 0
        self._read()
        atexit.register(self.keep)

    def _read(self) -> None:
        try:
            head, pixels = self.file.read_bytes().split(b"\n", 1)
            index = json.loads(head)
            if index["form"] != FORM:
                return
            kept = {}
            for path, (mark, w, h, stride, alpha, at, length) in index["pictures"].items():
                data = pixels[at:at + length]
                # the last row may stop short of the stride; fewer bytes than that would be read past the end
                if min(w, h) < 1 or at < 0 or len(data) != length or length < stride * (h - 1) + w * (4 if alpha else 3) \
                        or stride < w * (4 if alpha else 3):
                    return
                kept[path] = (mark, w, h, stride, bool(alpha), data)
            self.kept = kept
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return

    @staticmethod
    def _mark(path: str) -> str:
        st = os.stat(path)
        return f"{st.st_mtime_ns} {st.st_size}"

    def get(self, path: str) -> "GdkPixbuf.Pixbuf":
        """The icon file's picture at this size. Raises what GdkPixbuf raises for an unreadable one."""
        try:
            mark = self._mark(path)
        except OSError:
            mark = None
        have = self.kept.get(path)
        if have and have[0] == mark:
            _, w, h, stride, alpha, data = have
            return GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(data), GdkPixbuf.Colorspace.RGB, alpha, 8, w, h, stride)
        picture = GdkPixbuf.Pixbuf.new_from_file_at_size(path, self.size, self.size)
        if mark:
            self.kept[path] = (mark, picture.get_width(), picture.get_height(), picture.get_rowstride(),
                               picture.get_has_alpha(), picture.read_pixel_bytes().get_data())
            self.drawn += 1
        return picture

    def keep(self) -> None:
        """Write the pictures down if this run drew any; those whose icon file is gone or changed are dropped."""
        if not self.drawn:
            return
        index, blobs, at = {}, [], 0
        for path, (mark, w, h, stride, alpha, data) in self.kept.items():
            try:
                if self._mark(path) != mark:
                    continue
            except OSError:
                continue
            index[path] = (mark, w, h, stride, alpha, at, len(data))
            blobs.append(data)
            at += len(data)
        aside = None
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            fd, aside = tempfile.mkstemp(prefix=".pictures.", dir=self.file.parent)
            with os.fdopen(fd, "wb") as f:
                f.write(json.dumps({"form": FORM, "pictures": index}).encode() + b"\n" + b"".join(blobs))
            os.replace(aside, self.file)
            self.drawn = 0
        except OSError:
            if aside:
                Path(aside).unlink(missing_ok=True)
