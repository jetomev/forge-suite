"""The Tuck applet (Javier, 2026-10-10): a click on a tiled window tucks away the floating windows
covering it — not one beside it, not one of the same app (a dialog), not a sticky one."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "applets/common"))

import tempfile  # noqa: E402

import hfmode  # noqa: E402

# Never this computer's own settings: no file here = tuck-away on, as today.
hfmode.CONFIG = Path(tempfile.mkdtemp()) / "hypeforge/applets/layout.toml"


def load():
    loader = importlib.machinery.SourceFileLoader("hftuck", str(HERE / "applets/tuck/hypeforge-tuck"))
    spec = importlib.util.spec_from_loader("hftuck", loader)
    m = importlib.util.module_from_spec(spec)
    loader.exec_module(m)
    return m


def win(i, app, x, y, w, h, focused=False, pid=None, **kw):
    return dict({"id": i, "pid": pid or 100 + i, "app_id": app, "focused": focused, "nodes": [], "floating_nodes": [],
                 "rect": {"x": x, "y": y, "width": w, "height": h}}, **kw)


def tree(tiled, floating, name="1:Daily"):
    return {"nodes": [{"nodes": [{"type": "workspace", "name": name, "nodes": tiled,
                                  "floating_nodes": [dict(f, type="floating_con") for f in floating]}]}]}


class Tuck(unittest.TestCase):
    def setUp(self):
        self.t = load()
        self.chrome = win(1, "google-chrome", 0, 0, 2560, 1400, focused=True)

    def test_a_floating_window_covering_the_one_clicked_is_tucked(self):
        term = win(2, "Alacritty", 800, 300, 900, 600)
        self.assertEqual(self.t.to_tuck(tree([self.chrome], [term])), [2])

    def test_one_beside_it_stays(self):
        half = win(1, "google-chrome", 0, 0, 1270, 1400, focused=True)
        aside = win(2, "Alacritty", 1300, 300, 900, 600)
        self.assertEqual(self.t.to_tuck(tree([half], [aside])), [])

    def test_a_dialog_of_the_same_app_stays(self):
        save_as = win(3, "google-chrome", 900, 400, 700, 500, pid=101)
        self.assertEqual(self.t.to_tuck(tree([self.chrome], [save_as])), [], "a dialog never vanishes")

    def test_sticky_and_transient_ones_stay(self):
        sticky = win(4, "mpv", 100, 100, 400, 300, sticky=True)
        x11 = win(5, None, 100, 100, 400, 300, window_properties={"class": "Steam", "transient_for": 77})
        self.assertEqual(self.t.to_tuck(tree([self.chrome], [sticky, x11])), [])

    def test_nothing_when_a_floating_window_has_the_focus(self):
        chrome = win(1, "google-chrome", 0, 0, 2560, 1400)
        term = win(2, "Alacritty", 800, 300, 900, 600, focused=True)
        self.assertEqual(self.t.to_tuck(tree([chrome], [term])), [])

    def test_the_scratchpad_itself_is_never_looked_at(self):
        self.assertEqual(self.t.to_tuck(tree([self.chrome], [win(2, "x", 0, 0, 10, 10)], name="__i3_scratch")), [])


if __name__ == "__main__":
    unittest.main()


class NewWindowsInFloatingMode(unittest.TestCase):
    """Javier, 2026-12-08: "I opened Chrome. Claude minimized by itself … Then I open alacritty, and also the
    chrome window minimized". A new window is tiled for a moment before the window mode floats it."""

    def setUp(self):
        self.t = load()

    class Control:
        def __init__(self, trees):
            self.trees = list(trees)

        def ask(self, kind, payload=""):
            return self.trees.pop(0) if len(self.trees) > 1 else self.trees[0]

    def floating_mode(self, mode):
        from unittest import mock
        return mock.patch.object(self.t.hfmode, "mode", return_value=mode)

    def test_a_new_window_floated_meanwhile_tucks_nothing(self):
        chrome = win(1, "google-chrome", 0, 0, 1500, 900)
        new_tiled = win(2, "Alacritty", 0, 0, 2560, 1400, focused=True)
        new_floated = win(2, "Alacritty", 24, 52, 1500, 900, focused=True)
        waited = []
        assert self.t.to_tuck(tree([new_tiled], [chrome])) == [1]   # deciding at once: Chrome would vanish
        control = self.Control([tree([], [chrome, new_floated])])     # what Sway says after the wait
        with self.floating_mode("floating"):
            self.assertEqual(self.t.after_focus(control, sleep=waited.append), [])
        self.assertEqual(waited, [self.t.SETTLE])

    def test_a_really_tiled_window_still_tucks_what_covers_it(self):
        chrome = win(1, "google-chrome", 0, 0, 1500, 900)
        tiled = win(2, "Alacritty", 0, 0, 2560, 1400, focused=True)
        with self.floating_mode("floating"):
            self.assertEqual(self.t.after_focus(self.Control([tree([tiled], [chrome])]), sleep=lambda s: None), [1])

    def test_tuck_away_switched_off_in_windowforge_tucks_nothing(self):
        chrome = win(1, "google-chrome", 0, 0, 1500, 900)
        tiled = win(2, "Alacritty", 0, 0, 2560, 1400, focused=True)
        from unittest import mock
        with self.floating_mode("tiling"), \
                mock.patch.object(self.t.hfmode, "options", lambda: {"step": 32, "snap": True, "tuck": False}):
            self.assertEqual(self.t.after_focus(self.Control([tree([tiled], [chrome])]), sleep=lambda s: None), [])

    def test_tiling_mode_decides_at_once(self):
        chrome = win(1, "google-chrome", 0, 0, 1500, 900)
        tiled = win(2, "Alacritty", 0, 0, 2560, 1400, focused=True)
        waited = []
        with self.floating_mode("tiling"):
            self.assertEqual(self.t.after_focus(self.Control([tree([tiled], [chrome])]), sleep=waited.append), [1])
        self.assertEqual(waited, [])
