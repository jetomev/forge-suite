"""App icons drawn once and kept (#145, hfpictures), on throwaway folders."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "applets/common"))
import gi  # noqa: E402

gi.require_version("GdkPixbuf", "2.0")
import hfpictures  # noqa: E402

SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="{h}"><rect width="10" height="{h}" fill="{c}"/></svg>'


class Drawn(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = mock.patch.dict(os.environ, XDG_CACHE_HOME=str(self.root / "cache"))
        env.start()
        self.addCleanup(env.stop)
        quiet = mock.patch.object(hfpictures.atexit, "register")
        quiet.start()
        self.addCleanup(quiet.stop)
        self.icon = self.root / "a.svg"
        self.icon.write_text(SVG.format(h=10, c="#ff0000"))

    def pixels(self, pictures):
        p = pictures.get(str(self.icon))
        return p.get_width(), p.get_height(), p.get_rowstride(), p.get_has_alpha(), bytes(p.read_pixel_bytes().get_data())

    def test_the_kept_picture_is_the_drawn_one(self):
        for h in (10, 5):                        # a square one and a wide one
            self.icon.write_text(SVG.format(h=h, c="#ff0000"))
            first = hfpictures.Pictures(33)
            drawn = self.pixels(first)
            first.keep()
            again = hfpictures.Pictures(33)
            self.assertEqual(self.pixels(again), drawn)
            self.assertEqual(again.drawn, 0)

    def test_a_changed_icon_is_drawn_again(self):
        first = hfpictures.Pictures(32)
        red = self.pixels(first)
        first.keep()
        self.icon.write_text(SVG.format(h=10, c="#0000ff"))
        os.utime(self.icon, ns=(1, 1))
        self.assertNotEqual(self.pixels(hfpictures.Pictures(32)), red)

    def test_a_gone_icon_is_dropped_and_raises(self):
        first = hfpictures.Pictures(32)
        first.get(str(self.icon))
        self.icon.unlink()
        first.keep()
        again = hfpictures.Pictures(32)
        self.assertEqual(again.kept, {})
        with self.assertRaises(Exception):
            again.get(str(self.icon))

    def test_a_broken_file_only_costs_time(self):
        first = hfpictures.Pictures(32)
        good = self.pixels(first)
        first.keep()
        whole = first.file.read_bytes()
        for junk in (b"", b"no line", b"[]\n", b"{}\n", whole[:-100], whole.replace(b'"form": 1', b'"form": 0')):
            first.file.write_bytes(junk)
            self.assertEqual(self.pixels(hfpictures.Pictures(32)), good)


if __name__ == "__main__":
    unittest.main()
