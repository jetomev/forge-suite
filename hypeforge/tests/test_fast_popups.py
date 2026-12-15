"""Pop-ups on the mouse's screen, and the remembered app list and icons (#145), on throwaway folders."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE / "applets/common"), str(HERE / "applets/panels")]
import hfapps  # noqa: E402
import hfcache  # noqa: E402
import hficons  # noqa: E402
import hfscreen  # noqa: E402
import panelkit  # noqa: E402


def screen(name, x, focused=False, active=True, y=0):
    return {"name": name, "active": active, "focused": focused,
            "rect": {"x": x, "y": y, "width": 2560, "height": 1440}}


def seat(x, y, capabilities=3):
    return [{"name": "seat0", "capabilities": capabilities, "cursor": {"x": x, "y": y}}]


SCREENS = [screen("DP-3", 2560, focused=True), screen("DP-2", 0), screen("DP-1", 5120)]


class MouseScreen(unittest.TestCase):
    def name(self, seats, env=None, screens=SCREENS):
        return panelkit.output_in_use(screens, env=env or {}, seats=seats)["name"]

    def test_a_key_opens_on_the_mouses_screen(self):
        self.assertEqual(self.name(seat(6000, 700)), "DP-1")

    def test_the_line_between_two_screens_belongs_to_one(self):
        self.assertEqual(self.name(seat(2559, 0)), "DP-2")
        self.assertEqual(self.name(seat(2560, 0)), "DP-3")

    def test_a_screen_left_of_or_above_the_first(self):
        self.assertEqual(self.name(seat(-10, -10), screens=SCREENS + [screen("UP", -2560, y=-1440)]), "UP")

    def test_a_bar_click_wins(self):
        self.assertEqual(self.name(seat(6000, 700), {"HYPEFORGE_OUTPUT": "DP-2"}), "DP-2")

    def test_stock_sway_keeps_the_focused_screen(self):
        self.assertEqual(self.name([{"name": "seat0", "capabilities": 3}]), "DP-3")
        self.assertEqual(self.name([]), "DP-3")

    def test_no_mouse_keeps_the_focused_screen(self):
        self.assertEqual(self.name(seat(0, 0, capabilities=2)), "DP-3")

    def test_a_switched_off_screen_is_never_picked(self):
        self.assertEqual(self.name(seat(100, 100), screens=[SCREENS[0], screen("DP-2", 0, active=False)]), "DP-3")


class Remembered(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.apps = self.root / "data/applications"
        self.apps.mkdir(parents=True)
        env = mock.patch.dict(os.environ, XDG_CACHE_HOME=str(self.root / "cache"), XDG_DATA_HOME=str(self.root / "data"),
                              XDG_DATA_DIRS=str(self.root / "system"), HOME=str(self.root))
        env.start()
        self.addCleanup(env.stop)
        self.entry("editor", "Editor")

    def entry(self, app_id, name):
        (self.apps / f"{app_id}.desktop").write_text(
            f"[Desktop Entry]\nType=Application\nName={name}\nExec={app_id} %f\nIcon={app_id}\nCategories=Utility;Office;\n")

    def test_the_second_run_reads_no_entry_and_answers_the_same(self):
        first = hfapps.apps()
        with mock.patch.object(hfapps, "read_apps", side_effect=AssertionError("read again")):
            self.assertEqual(hfapps.apps(), first)
        self.assertEqual(first["editor"]["categories"], {"Utility", "Office"})

    def test_an_app_added_edited_or_removed_shows_at_once(self):
        hfapps.apps()
        self.entry("player", "Player")
        self.assertEqual(set(hfapps.apps()), {"editor", "player"})
        self.entry("editor", "Better Editor")
        self.assertEqual(hfapps.apps()["editor"]["name"], "Better Editor")
        (self.apps / "player.desktop").unlink()
        self.assertEqual(set(hfapps.apps()), {"editor"})

    def test_a_broken_or_unwritable_cache_only_costs_time(self):
        hfapps.apps()
        for junk in ("{half", "[]", '{"stamp": 1}'):
            (hfcache.folder() / "apps.json").write_text(junk)
            self.assertIn("editor", hfapps.apps())
        with mock.patch.object(hfcache, "folder", return_value=Path("/proc/nowhere")):
            self.assertIn("editor", hfapps.apps())

    def test_icons_are_remembered_until_a_folder_changes(self):
        folder = self.root / "data/icons/hicolor/scalable/apps"
        folder.mkdir(parents=True)
        (self.root / "data/icons/hicolor/index.theme").write_text("[Icon Theme]\nDirectories=scalable/apps\n")
        (folder / "editor.svg").write_text("<svg/>")
        first = hficons.Icons(themes=("hicolor",))
        self.assertEqual(first.find("editor"), str(folder / "editor.svg"))
        self.assertIsNone(first.find("hf-no-such-icon"))
        first.keep()
        again = hficons.Icons(themes=("hicolor",))
        self.assertEqual(again.cache, {"editor": str(folder / "editor.svg"), "hf-no-such-icon": None})
        (folder / "hf-no-such-icon.svg").write_text("<svg/>")
        os.utime(folder, ns=(1, 1))             # whatever the clock's step, a changed folder
        self.assertEqual(hficons.Icons(themes=("hicolor",)).find("hf-no-such-icon"), str(folder / "hf-no-such-icon.svg"))


if __name__ == "__main__":
    unittest.main()
