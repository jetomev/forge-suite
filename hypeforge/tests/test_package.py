"""The package and a new home (KognogOS #13): nothing of the test desktop goes in, and the first login gives a
home its settings once, never touching one that has them."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "packaging"))
import stage  # noqa: E402


class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp())
        cls.share = stage.stage(cls.root)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root)

    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)

    def login(self, on=("DP-1",), keymap="us"):
        drm = self.home / "drm"
        for name in on:
            (drm / f"card1-{name}").mkdir(parents=True)
            (drm / f"card1-{name}/status").write_text("connected\n")
        (drm / "card1-HDMI-A-9").mkdir(parents=True)
        (drm / "card1-HDMI-A-9/status").write_text("disconnected\n")
        (self.home / "vconsole.conf").write_text(f"KEYMAP={keymap}\n")
        env = {"HOME": str(self.home), "PATH": os.environ["PATH"], "HYPEFORGE_DRM": str(drm),
               "HYPEFORGE_VCONSOLE": str(self.home / "vconsole.conf"), "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.run([str(self.share / "sway-hypeforge/hypeforge-first-login")], env=env,
                              capture_output=True, text=True, timeout=90)

    def applet(self, name):
        return tomllib.loads((self.home / f".config/hypeforge/applets/{name}.toml").read_text())

    def test_nothing_of_the_test_desktop(self):
        self.assertEqual(stage.leftovers(self.root / "usr/share"), [])

    def test_a_leftover_is_found(self):
        bad = self.home / "share/x.toml"
        bad.parent.mkdir()
        bad.write_text('# DP-2 in a note is fine\nscreens = ["DP-2"]\n')
        self.assertEqual(len(stage.leftovers(bad.parent)), 1)

    def test_every_path_in_the_sway_settings_exists(self):
        import re
        for name in ("sway/config", "sway/config-buttons", "sway/waybar/modules.jsonc", "themes/templates/mako.conf.tmpl"):
            for path in set(re.findall(r"/usr/share/hypeforge/([\w./-]+)", (self.share / name).read_text())):
                self.assertTrue((self.share / path).exists(), f"{name}: {path}")

    def test_a_new_home(self):
        done = self.login(("DP-1", "eDP-1"), "de-latin1")
        self.assertEqual(done.returncode, 0, done.stderr)
        sway = (self.home / ".config/sway/config").read_text()
        self.assertIn(f"include {self.share}/sway/config", sway)
        self.assertIn("\ninclude ~/.config/sway/outputs\n", sway)       # displayForge looks for this very line
        self.assertIn("xkb_layout de\n", sway)
        self.assertEqual(self.applet("placement")["screens"], ["eDP-1", "DP-1"])
        self.assertEqual(self.applet("workspaces")["screens"], ["eDP-1", "DP-1"])
        for made in (".config/sway/waybar/config.jsonc", ".config/hypeforge/theme/sway.conf", ".config/mako/config"):
            self.assertTrue((self.home / made).is_file(), made)

    def test_the_order_of_spots(self):
        for count in (1, 2, 3):
            shutil.rmtree(self.home / "drm", ignore_errors=True)
            shutil.rmtree(self.home / ".config", ignore_errors=True)
            self.login([f"DP-{n}" for n in range(1, count + 1)])
            rows = [(r["screen"], r["spot"]) for r in self.applet("placement")["order"]]
            self.assertEqual(len(rows), len(set(rows)))
            self.assertEqual(len(rows), 3 * count)
        # three screens: the very order the repository ships
        ours = tomllib.loads((REPO / "applets/placement/placement.toml").read_text())["order"]
        self.assertEqual(rows, [(r["screen"], r["spot"]) for r in ours])

    def test_a_home_with_settings_is_left_alone(self):
        own = self.home / ".config/sway/config"
        own.parent.mkdir(parents=True)
        own.write_text("mine\n")
        self.assertEqual(self.login().returncode, 0)
        self.assertEqual(own.read_text(), "mine\n")
        self.assertFalse((self.home / ".config/hypeforge").exists())

    def test_a_file_that_exists_stays(self):
        mine = self.home / ".config/mc/ini"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine\n")
        self.login()
        self.assertEqual(mine.read_text(), "mine\n")

    def test_no_screen_and_an_unknown_keyboard(self):
        self.assertEqual(self.login((), "nonsense; exec x").returncode, 0)
        self.assertIn("xkb_layout us\n", (self.home / ".config/sway/config").read_text())


if __name__ == "__main__":
    unittest.main()
