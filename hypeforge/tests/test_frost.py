"""The frost (MA-5, #83): the SwayFX login's bar is see-through, every style that asks for it, and plain
Sway's bar never is. Throwaway folders; nothing here touches the desktop."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]


def load(path, name):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    loader.exec_module(m)
    return m


ht = load(HERE / "applets/theme/hypeforge-theme", "ht_frost")
bar = load(HERE / "applets/bar/hypeforge-bar", "bar_frost")
FROSTED = ("macos", "kde", "cosmic", "windows-11", "rice")      # the styles whose [fx] asks for it
SOLID = ("classic", "mac-os-9")


class TheFrostFile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.place = ht.Place(Path(self.tmp.name))
        self.wall = Path(self.tmp.name) / "w.jpg"
        self.wall.write_bytes((HERE / "assets/lock/kognogos-mocha-blurred.jpg").read_bytes())

    def tearDown(self):
        self.tmp.cleanup()

    def frost(self, style, theme="kognogos-mocha"):
        ht.apply(style, theme, self.place, wallpaper=str(self.wall), reload=False, say=lambda *_: None)
        return (self.place.root / "hypeforge/theme/frost.css").read_text()

    def test_every_frosted_style_makes_its_bar_see_through(self):
        for style in FROSTED:
            with self.subTest(style=style):
                css = self.frost(style)
                for name in ("hf_bar", "hf_island", "hf_menubar_bg"):
                    m = re.search(rf"@define-color {name} rgba\(\d+, \d+, \d+, ([0-9.]+)\);", css)
                    self.assertIsNotNone(m, f"{style}: {name} not frosted")
                    self.assertLess(float(m.group(1)), 1.0)

    def test_the_solid_styles_stay_solid(self):
        for style in SOLID:
            with self.subTest(style=style):
                self.assertNotIn("@define-color", self.frost(style))

    def test_macos_dock_takes_its_own_opacity(self):
        css = self.frost("macos")
        self.assertRegex(css, r"@define-color hf_island rgba\(\d+, \d+, \d+, 0\.62\);")
        self.assertRegex(css, r"@define-color hf_bar rgba\(\d+, \d+, \d+, 0\.72\);")

    def test_the_frost_keeps_the_theme_colour(self):
        """Only the see-through changes: the colour is the theme's own bar colour."""
        st, th = ht.styles()["kde"], ht.themes()["kognogos-mocha"]
        r, g, b = ht.hex_rgb(ht.resolve("bar_bg", st, th))
        self.assertIn(f"@define-color hf_bar rgba({r}, {g}, {b}, 0.86);", ht.frost_colors(st, th))

    def test_a_wrong_opacity_is_refused(self):
        st = ht.styles()["kde"]
        st = dict(st, fx=dict(st["fx"], bar_opacity=0))
        with self.assertRaises(ht.LookError):
            ht.frost_colors(st, ht.themes()["kognogos-mocha"])

    def test_plain_sway_never_reads_it(self):
        """The frost lives in its own file; nothing plain Sway's bar reads imports it."""
        self.frost("macos")
        for f in (self.place.root / "hypeforge/theme").glob("*"):
            if f.is_file() and f.name != "frost.css":
                self.assertNotIn("frost.css", f.read_text(errors="replace"), f.name)

    def test_the_blur_reaches_the_bars_by_their_own_names(self):
        """SwayFX matches a bar by its exact name; macOS's and COSMIC's bars aren't called "waybar"."""
        for style, names in (("macos", ("menubar", "dock")), ("cosmic", ("panel", "dock")), ("kde", ("waybar",))):
            self.frost(style)
            fx = (self.place.root / "hypeforge/theme/fx.conf").read_text()
            for name in names:
                with self.subTest(style=style, bar=name):
                    self.assertIn(f'layer_effects "{name}" {{\n    blur enable;', fx)


class TheBarChoosesItsStylesheet(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.frost = t / "frost.css"
        self.conf = t / "waybar"
        self.conf.mkdir()
        (self.conf / "style.css").write_text("window#waybar { background: @hf_bar; }\n")
        self.run_dir = t / "run"
        self.run_dir.mkdir()
        self.p = [mock.patch.object(bar, "FROST", self.frost), mock.patch.object(bar, "CONF", self.conf),
                  mock.patch.object(bar, "RUN", self.run_dir)]
        for x in self.p:
            x.start()

    def tearDown(self):
        for x in self.p:
            x.stop()
        self.tmp.cleanup()

    def test_on_swayfx_the_frost_comes_after_the_style(self):
        self.frost.write_text("@define-color hf_bar rgba(30, 30, 46, 0.72);\n")
        with mock.patch.object(bar, "on_swayfx", return_value=True):
            sheet = bar.stylesheet()
        text = sheet.read_text()
        self.assertEqual(sheet, self.run_dir / "style-fx.css")
        self.assertLess(text.index(str(self.conf / "style.css")), text.index(str(self.frost)),
                        "the frost must come last, so its colours win")

    def test_plain_sway_keeps_the_style_alone(self):
        self.frost.write_text("@define-color hf_bar rgba(30, 30, 46, 0.72);\n")
        with mock.patch.object(bar, "on_swayfx", return_value=False):
            self.assertEqual(bar.stylesheet(), self.conf / "style.css")

    def test_a_solid_style_on_swayfx_keeps_the_style_alone(self):
        self.frost.write_text("/* no frost in this style */\n")
        with mock.patch.object(bar, "on_swayfx", return_value=True):
            self.assertEqual(bar.stylesheet(), self.conf / "style.css")

    def test_no_frost_file_keeps_the_style_alone(self):
        with mock.patch.object(bar, "on_swayfx", return_value=True):
            self.assertEqual(bar.stylesheet(), self.conf / "style.css")

    def test_swayfx_is_told_apart_from_sway(self):
        # SwayFX 0.6's real answer (12/02/2026); plain Sway 1.12's has no sway_original_version
        fx = mock.Mock(returncode=0, stdout='{"human_readable": "0.6-fd71a6b (Oct 10 2026, branch \'HEAD\')", '
                                            '"sway_original_version": "1.12.0", "variant": "sway", "major": 0}')
        plain = mock.Mock(returncode=0, stdout='{"human_readable": "1.12", "variant": "sway", "major": 1}')
        with mock.patch.object(bar.subprocess, "run", return_value=fx):
            self.assertTrue(bar.on_swayfx())
        with mock.patch.object(bar.subprocess, "run", return_value=plain):
            self.assertFalse(bar.on_swayfx())
        with mock.patch.object(bar.subprocess, "run", side_effect=OSError):
            self.assertFalse(bar.on_swayfx())


if __name__ == "__main__":
    unittest.main()
