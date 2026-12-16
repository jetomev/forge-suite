"""Title bars on floating windows and the window menu (D-110, Javier, 2026-10-17: "Theme title bars…
Middle mouse click for minimize… Right click mouse, window menu… an option to make floating window, or get
it back into the greed")."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]


def load(name, path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


win = load("hf_window", REPO / "applets/window/hypeforge-window")
ht = load("hf_theme_w", REPO / "applets/theme/hypeforge-theme")


class Borders(unittest.TestCase):
    def test_a_floating_window_gets_the_title_bar_and_loses_it_in_the_grid(self):
        self.assertEqual(win.wanted({"pid": 1, "type": "floating_con", "border": "pixel"}, "pixel 2", "normal 2"), "normal 2")
        self.assertEqual(win.wanted({"pid": 1, "type": "con", "border": "normal"}, "pixel 2", "normal 2"), "pixel 2")
        self.assertIsNone(win.wanted({"pid": 1, "type": "floating_con", "border": "normal"}, "pixel 2", "normal 2"))

    def test_an_app_with_its_own_bar_never_gets_ours(self):
        """Javier: "if their bar is fixed, then they keep it and ours does not show"."""
        self.assertIsNone(win.wanted({"pid": 1, "type": "floating_con", "border": "csd"}, "pixel 2", "normal 2",
                                     prog="gnome-calculator"))

    def test_a_terminal_draws_no_bar_of_its_own_so_it_gets_ours(self):
        """Alacritty floated asks to draw its own bar and draws none (F-55; the bench, 10-17). Every Forge app
        runs in it."""
        con = {"pid": 1, "type": "floating_con", "border": "csd"}
        self.assertEqual(win.wanted(con, "pixel 2", "normal 2", prog="alacritty"), "normal 2")
        self.assertIsNone(win.wanted(con, "pixel 2", "normal 2", prog="gnome-calculator"))

    def test_chrome_and_claude_never_get_ours_on_top_of_their_own(self):
        """#144 (Javier, 2026-12-08: "Yes, fix it that way"): after a login Sway called them "normal", not
        "csd", and they got our bar on top of theirs. Floating, they go back to csd whatever Sway says."""
        for app_id, prog in (("google-chrome", "chrome"), ("com.anthropic.Claude", "claude-desktop")):
            for border in ("normal", "pixel"):
                con = {"pid": 1, "type": "floating_con", "border": border, "app_id": app_id}
                self.assertEqual(win.wanted(con, "pixel 2", "normal 2", prog=prog), "csd", (app_id, border))
            con = {"pid": 1, "type": "floating_con", "border": "csd", "app_id": app_id}
            self.assertIsNone(win.wanted(con, "pixel 2", "normal 2", prog=prog))
        # known by its program name alone (an XWayland window has no app_id)
        con = {"pid": 1, "type": "floating_con", "border": "normal", "app_id": None}
        self.assertEqual(win.wanted(con, "pixel 2", "normal 2", prog="chrome"), "csd")
        # tiled, nothing changes: the grid's thin frame, as before
        con = {"pid": 1, "type": "con", "border": "normal", "app_id": "google-chrome"}
        self.assertEqual(win.wanted(con, "pixel 2", "normal 2", prog="chrome"), "pixel 2")
        # any other program that Sway calls "normal" still gets ours
        con = {"pid": 1, "type": "floating_con", "border": "pixel", "app_id": "org.gnome.Calculator"}
        self.assertEqual(win.wanted(con, "pixel 2", "normal 2", prog="gnome-calculator"), "normal 2")

    def test_a_style_with_title_bars_on_tiled_windows_keeps_them(self):
        self.assertIsNone(win.wanted({"pid": 1, "type": "con", "border": "normal"}, "normal 1", "normal 1"))


class EveryStyle(unittest.TestCase):
    def test_every_style_gives_floating_windows_the_title_bar(self):
        for slug, style in ht.styles().items():
            shape = style.get("shape", {})
            self.assertTrue(ht.sway_floating_border(shape).startswith("normal "), slug)
            self.assertIn("title_align", ht.sway_titlebar(style), slug)

    def test_tiled_windows_keep_what_each_style_says(self):
        """Floating windows only (Javier's pick); KDE and Mac OS 9 had title bars everywhere as approved."""
        for slug, style in ht.styles().items():
            shape = style.get("shape", {})
            want = "normal" if shape.get("titlebar") else "pixel"
            self.assertTrue(ht.sway_border(shape).startswith(want), slug)


class TheClicks(unittest.TestCase):
    def setUp(self):
        self.conf = (REPO / "sway/config").read_text()

    def test_the_title_bar_clicks(self):
        self.assertRegex(self.conf, r"\n\s*bindsym button2 focus, exec \S*applets/window/hypeforge-window middle\n")
        self.assertRegex(self.conf, r"\n\s*bindsym button3 focus, exec \S*applets/window/hypeforge-window menu\n")
        self.assertNotRegex(self.conf, r"bindsym (--whole-window|--border) button[23]",
                            "the clicks are for the title bar only, never inside a window")

    def test_the_float_key_no_longer_forces_the_plain_frame(self):
        line = re.search(r"bindsym \$mod\+Shift\+space (.+)", self.conf).group(1)
        self.assertNotIn("border pixel", line)

    def test_the_watcher_starts_at_login(self):
        self.assertIn("hypeforge-watch window ~/Programs/forge-suite/hypeforge/applets/window/hypeforge-window watch",
                      self.conf)


if __name__ == "__main__":
    unittest.main()


class TheMiddleClick(unittest.TestCase):
    """windowForge D-6 / D-131 (Javier, 2026-12-08): "tuck-away in floating: no"."""

    class FakeSway:
        def __init__(self):
            self.sent = []

        def run(self, cmd):
            self.sent.append(cmd)
            return [{"success": True}]

    def test_floating_mode_tucks_nothing(self):
        s = self.FakeSway()
        self.assertFalse(win.middle("floating", s))
        self.assertEqual(s.sent, [])

    def test_tiling_mode_tucks_the_window_away(self):
        s = self.FakeSway()
        self.assertTrue(win.middle("tiling", s))
        self.assertEqual(s.sent, ["move scratchpad"])


class MaximizedStaysPut(unittest.TestCase):
    """D-134 (Javier, 2026-12-16): "Maximized windows, I can drag them, and they shouldn't until they are
    brought back to floating". Our Sway (patch 8) is told, and won't drag it."""

    def press(self, con, saved, folder):
        sent = []
        tree = {"nodes": [{"nodes": [{"type": "workspace", "rect": {"x": 0, "y": 30, "width": 1280, "height": 690},
                                      "nodes": [], "floating_nodes": [con]}]}]}

        class FakeSway:
            def ask(self, *_):
                return tree

            def run(self, *cmds):
                sent.extend(cmds)
                return [{"success": True}] * len(cmds)
        file = Path(folder) / "maximized.json"
        file.write_text(json.dumps(saved))
        with mock.patch.object(win, "Sway", FakeSway), mock.patch.object(win, "MAXED", file), \
                mock.patch.object(win, "gap", lambda: 10):
            self.assertTrue(win.maximize(7))
        return sent

    def test_sway_is_told_the_size_and_told_again_when_it_goes_back(self):
        con = {"id": 7, "pid": 1, "type": "floating_con", "deco_rect": {"height": 24},
               "rect": {"x": 100, "y": 124, "width": 600, "height": 400}}
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(self.press(con, {}, folder)[-1], "[con_id=7] maximized 1260 670")
            back = self.press(con, {"7": {"x": 100, "y": 100, "width": 600, "height": 424}}, folder)
        self.assertEqual(back[-1], "[con_id=7] maximized 0 0")

    def test_our_sway_knows_the_word(self):
        patch = (REPO / "sway-hypeforge/0008-maximized-stays-put.patch").read_text()
        self.assertIn('{ "maximized", cmd_maximized }', patch)


class TheDoubleClick(unittest.TestCase):
    def test_the_title_bar_double_click_maximizes(self):
        conf = (REPO / "sway/config-buttons").read_text()
        self.assertRegex(conf, r"\n\s*titlebar_double_click exec \S*applets/window/hypeforge-window maximize\n")

    def test_our_sway_carries_the_patch(self):
        self.assertTrue((REPO / "sway-hypeforge/0007-titlebar-double-click.patch").is_file())
