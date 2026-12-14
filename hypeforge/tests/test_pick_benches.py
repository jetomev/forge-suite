"""pick-benches.py names the benches hypeforge/CLAUDE.md asks for, and only benches that exist."""
import importlib.util
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location("pick_benches", SCRIPTS / "pick-benches.py")
pb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pb)


def scripts(*files):
    return {b.split()[0] for b in pb.pick([f"hypeforge/{f}" for f in files])[0]}


class PickBenches(unittest.TestCase):
    def test_every_named_bench_exists(self):
        for _, benches in pb.RULES:
            for b in benches:
                self.assertTrue((SCRIPTS / b.split()[0]).exists(), b)

    def test_every_bench_is_asked_for_by_something(self):
        named = {b.split()[0] for _, benches in pb.RULES for b in benches}
        self.assertEqual({p.name for p in SCRIPTS.glob("*-bench.py")} - named, set())

    def test_the_written_rules(self):
        self.assertIn("headless-check.py", scripts("applets/common/hfplace.py"))
        self.assertIn("sound-reload-bench.py", scripts("applets/common/hfbar.py"))
        self.assertLessEqual({"bar-bench.py", "bar-guard-bench.py"}, scripts("applets/bar/hypeforge-bar"))
        self.assertLessEqual({"titlebar-paint-bench.py", "winkey-bench.py"}, scripts("sway-hypeforge/0001-titlebar-buttons.patch"))
        self.assertLessEqual({"style-preview.py", "switch-bench.py", "theme-bench.py", "look-switch-bench.py"},
                             scripts("sway/waybar/style.css"))

    def test_documents_ask_for_nothing_and_an_uncovered_applet_is_said(self):
        self.assertEqual(pb.pick(["hypeforge/docs/THEME.md", "README.md"]), ({}, []))
        self.assertEqual(pb.pick(["hypeforge/applets/printers/hypeforge-printers"]), ({}, ["applets/printers/hypeforge-printers"]))


if __name__ == "__main__":
    unittest.main()
