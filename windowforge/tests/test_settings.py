"""windowForge's settings: hypeForge's own files read and written back the same (D-1, D-3, D-4)."""
import tempfile
import unittest
from pathlib import Path

from windowforge import settings as S

REPO = Path(__file__).resolve().parents[2]
HIS_PLACEMENT = REPO / "hypeforge/applets/placement/placement.toml"   # his order of 2026-10-07
# the release tarball holds only windowforge/: the checks against hypeForge's own code run in the repository
beside_hypeforge = unittest.skipUnless(HIS_PLACEMENT.is_file(), "hypeForge's folder isn't beside this one")


class PlacementFile(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    @beside_hypeforge
    def test_his_file_reads_as_his_order_in_quarters(self):
        p = S.Placement.load(HIS_PLACEMENT)
        self.assertEqual(p.order, S.HIS_ORDER)
        self.assertEqual(p.screens, ["DP-3", "DP-2", "DP-1"])
        self.assertTrue(p.enabled)

    @beside_hypeforge
    def test_written_file_gives_placement_the_same_places_as_his(self):
        """What hypeForge's applet does with the file is unchanged by a load and save."""
        import sys, tomllib
        sys.path.insert(0, str(REPO / "hypeforge/applets/common"))
        import hfplace
        rows = lambda f: [(int(o["screen"]) - 1, o["spot"]) for o in tomllib.loads(f.read_text())["order"]]
        p = S.Placement.load(HIS_PLACEMENT)
        out = self.tmp / "placement.toml"
        p.save(out, backups=self.tmp / "b")
        self.assertEqual(hfplace.tidy(rows(out)), hfplace.tidy(rows(HIS_PLACEMENT)))
        mine, his = tomllib.loads(out.read_text()), tomllib.loads(HIS_PLACEMENT.read_text())
        self.assertEqual(mine["screens"], his["screens"])
        self.assertEqual(mine["enabled"], his["enabled"])

    def test_rows_placement_would_skip_are_not_shown(self):
        f = self.tmp / "p.toml"
        f.write_text('enabled = true\nscreens = ["A", "B"]\norder = [\n'
                     '{ screen = 1, spot = "top-left" },\n{ screen = 1, spot = "whole" },\n'
                     '{ screen = 2, spot = "fill" },\n{ screen = 2, spot = "bottom-left" },\n'
                     '{ screen = 2, spot = "bottom-left" },\n{ screen = 2, spot = "middle" }]\n')
        self.assertEqual(S.Placement.load(f).order, [(1, "whole"), (2, "whole"), (2, "bottom-left")])

    def test_problems_stop_a_save(self):
        A = ["A", "B", "C"]
        five = [(1, "whole"), (1, "top-left"), (1, "top-right"), (1, "bottom-left"), (1, "bottom-right")]
        p = S.Placement(screens=A, order=five)
        self.assertTrue(p.problems())
        with self.assertRaises(ValueError):
            p.save(self.tmp / "x.toml", backups=self.tmp / "b")
        self.assertFalse((self.tmp / "x.toml").exists())
        for bad in ([(4, "whole")], [], [(1, "top-left")], [(1, "whole"), (1, "whole")],
                    [(1, "whole"), (1, "top-left"), (1, "top-left")]):
            self.assertTrue(S.Placement(screens=A, order=bad).problems(), bad)
        self.assertEqual(S.Placement(screens=A, order=five[:4] + [(2, "whole")]).problems(), [])

    def test_backup_before_writing(self):
        out = self.tmp / "placement.toml"
        old = 'enabled = true\nscreens = ["DP-3"]\norder = [{ screen = 1, spot = "fill" }]\n'
        out.write_text(old)
        backup = S.Placement(screens=["A"], order=[(1, "whole")]).save(out, backups=self.tmp / "b")
        self.assertEqual(backup.read_text(), old)

    def test_changes_names_the_windows_that_move(self):
        # the design page's example: a tenth window, the middle screen's bottom left
        self.assertEqual(S.changes(S.HIS_ORDER, S.HIS_ORDER + [(1, "bottom-left")]), [10])
        swapped = S.HIS_ORDER[:3] + [S.HIS_ORDER[4], S.HIS_ORDER[3]] + S.HIS_ORDER[5:]
        self.assertEqual(S.changes(S.HIS_ORDER, swapped), [4, 5])


class LayoutFile(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_todays_file_with_only_the_mode_reads_with_todays_behaviour(self):
        f = self.tmp / "layout.toml"
        f.write_text('mode = "tiling"\n')
        self.assertEqual(S.Windows.load(f), S.Windows(mode="tiling", step=32, snap=True))

    def test_no_file_is_floating(self):
        self.assertEqual(S.Windows.load(self.tmp / "none.toml").mode, "floating")

    def test_round_trip(self):
        w = S.Windows(mode="tiling", step=48, snap=False)
        w.save(self.tmp / "layout.toml", backups=self.tmp / "b")
        self.assertEqual(S.Windows.load(self.tmp / "layout.toml"), w)
        self.assertEqual(w.step_name(), "Large")

    def test_nonsense_values_fall_back(self):
        f = self.tmp / "layout.toml"
        f.write_text('mode = "spiral"\nstep = 5000\nsnap = "yes"\n')
        self.assertEqual(S.Windows.load(f), S.Windows())


if __name__ == "__main__":
    unittest.main()
