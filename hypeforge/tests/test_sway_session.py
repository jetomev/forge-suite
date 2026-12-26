"""The "Sway (hypeForge)" login never breaks on a Sway update (Javier, 2026-10-17: "whenever sway
updates, it does not brake our system"): our build runs only when it is the system's Sway version and
starts; otherwise the system's Sway runs and the buttons are off (D-111)."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SESSION = REPO / "sway-hypeforge/hypeforge-session"
PACKAGED = "/opt/sway-hypeforge/bin/sway"


class Session(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.bin = self.home / "bin"
        self.bin.mkdir()
        self.ran = self.home / "ran.txt"
        # The script under test, with the package's place moved into this temporary home: on a computer with the
        # package installed, the real one started the real Sway from here (2026-12-25). The rest is the script's own.
        script = SESSION.read_text()
        self.assertEqual(script.count(PACKAGED), 1, "the package's place moved: these tests would start the real Sway")
        self.packaged = self.home / "opt/sway-hypeforge/bin/sway"
        self.session = self.home / "repo/sway-hypeforge/hypeforge-session"
        self.session.parent.mkdir(parents=True)
        self.session.write_text(script.replace(PACKAGED, str(self.packaged)))
        (self.home / "repo/sway").symlink_to(REPO / "sway")

    def fake(self, path: Path, version: str | None):
        """A stand-in sway: prints its version, or records how it was started."""
        path.parent.mkdir(parents=True, exist_ok=True)
        answer = f'echo "sway version {version}"' if version else "exit 127"
        path.write_text(f'#!/bin/sh\nif [ "$1" = "--version" ]; then {answer}; exit; fi\n'
                        f'echo "$0 $* fallback=$HYPEFORGE_SWAY_FALLBACK" > {self.ran}\n')
        path.chmod(0o755)

    def start(self, *args):
        env = dict(os.environ, HOME=str(self.home), PATH=f"{self.bin}:/usr/bin:/bin",
                   XDG_RUNTIME_DIR=str(self.home / "run"))
        (self.home / "run").mkdir(exist_ok=True)
        (self.home / ".config/sway").mkdir(parents=True, exist_ok=True)
        (self.home / ".config/sway/config-buttons").write_text("include ~/.config/sway/config\ntitlebar_buttons floating\n")
        env.pop("HYPEFORGE_SWAY_FALLBACK", None)
        subprocess.run(["sh", str(self.session), *args], env=env, timeout=10)
        return self.ran.read_text()

    def ours(self):
        return self.home / ".local/opt/sway-hypeforge/current/bin/sway"

    def test_ours_runs_when_it_matches_the_system(self):
        self.fake(self.bin / "sway", "1.12")
        self.fake(self.ours(), "1.12-d474619 (Oct 17 2026, branch 'master')")
        ran = self.start()
        self.assertIn(str(self.ours()), ran)
        self.assertIn(str(self.home / "run/hypeforge-config-buttons"), ran,
                      "this login's own copy: a later build's new lines never reach the running one")
        self.assertEqual((self.home / "run/hypeforge-config-buttons").read_text(),
                         (REPO / "sway/config-buttons").read_text(), "the repo's lines, matching the build")
        self.assertTrue(ran.rstrip().endswith("fallback="), ran)

    def test_the_packages_build_comes_before_the_home_folders(self):
        self.fake(self.bin / "sway", "1.12")
        self.fake(self.ours(), "1.12")
        self.fake(self.packaged, "1.12")
        self.assertTrue(self.start().startswith(str(self.packaged)))

    def test_a_sway_update_falls_back_to_the_systems_sway(self):
        self.fake(self.bin / "sway", "1.13")
        self.fake(self.ours(), "1.12")
        ran = self.start()
        self.assertTrue(ran.startswith(str(self.bin / "sway")), ran)
        self.assertNotIn("config-buttons", ran, "stock Sway would show an error on the button lines")
        self.assertIn("fallback=1.12:1.13", ran)

    def test_a_build_that_doesnt_start_falls_back_too(self):
        """wlroots updated under it: our sway can't even print its version."""
        self.fake(self.bin / "sway", "1.12")
        self.fake(self.ours(), None)
        ran = self.start()
        self.assertTrue(ran.startswith(str(self.bin / "sway")), ran)
        self.assertIn("fallback=none:1.12", ran)

    def test_no_build_at_all_falls_back(self):
        self.fake(self.bin / "sway", "1.12")
        self.assertIn("fallback=none:1.12", self.start())

    def test_the_safe_mode_is_the_systems_sway(self):
        self.fake(self.bin / "sway", "1.12")
        self.fake(self.packaged, "1.12")
        ran = self.start("--safe")
        self.assertTrue(ran.startswith(str(self.bin / "sway")), ran)
        self.assertNotIn("--safe", ran)

    def test_a_first_login_that_fails_never_stops_the_login(self):
        self.fake(self.bin / "sway", "1.12")
        first = self.session.parent / "hypeforge-first-login"
        first.write_text("#!/bin/sh\ntouch \"$HOME/first\"\nexit 1\n")
        first.chmod(0o755)
        self.assertIn("--unsupported-gpu", self.start())
        self.assertTrue((self.home / "first").exists())
        # once the home is set up it is not run again
        (self.home / "first").unlink()
        (self.home / ".config/sway/config").write_text("")
        self.start()
        self.assertFalse((self.home / "first").exists())

    def test_stock_sways_config_never_has_the_button_lines(self):
        self.assertNotIn("titlebar_button", (REPO / "sway/config").read_text())
        self.assertIn("include ~/.config/sway/config", (REPO / "sway/config-buttons").read_text())


if __name__ == "__main__":
    unittest.main()
