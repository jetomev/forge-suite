"""windowForge's settings: hypeForge's own files read and written back the same (D-1, D-2)."""
import tempfile
import unittest
from pathlib import Path

from windowforge import settings as S

REPO = Path(__file__).resolve().parents[2]
HIS_PLACEMENT = REPO / "hypeforge/applets/placement/placement.toml"   # his order of 2026-10-07


class PlacementFile(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_his_file_reads_as_his_order_of_screens(self):
        p = S.Placement.load(HIS_PLACEMENT)
        self.assertEqual(p.order, S.HIS_ORDER)
        self.assertEqual(p.screens, ["DP-3", "DP-2", "DP-1"])
        self.assertTrue(p.enabled)

    def test_the_spot_follows_the_screen(self):
        self.assertEqual(S.spots([1, 2, 1, 1, 2]),
                         [(1, "fill"), (2, "fill"), (1, "right"), (1, "under-right"), (2, "right")])

    def test_written_file_gives_placement_the_same_rows_as_his(self):
        """What hypeForge's applet reads (screen + spot) is unchanged by a load and save."""
        import tomllib
        p = S.Placement.load(HIS_PLACEMENT)
        out = self.tmp / "placement.toml"
        p.save(out, backups=self.tmp / "b")
        mine, his = tomllib.loads(out.read_text()), tomllib.loads(HIS_PLACEMENT.read_text())
        self.assertEqual(mine["order"], his["order"])
        self.assertEqual(mine["screens"], his["screens"])
        self.assertEqual(mine["enabled"], his["enabled"])

    def test_a_row_placement_would_skip_is_not_shown(self):
        f = self.tmp / "p.toml"
        f.write_text('enabled = true\nscreens = ["A", "B"]\norder = [\n'
                     '{ screen = 1, spot = "right" },\n{ screen = 1, spot = "fill" },\n'
                     '{ screen = 2, spot = "fill" },\n{ screen = 2, spot = "under-right" }]\n')
        self.assertEqual(S.Placement.load(f).order, [1, 2])

    def test_problems_stop_a_save(self):
        p = S.Placement(screens=["A", "B", "C"], order=[1, 1, 1, 1])
        self.assertTrue(p.problems())
        with self.assertRaises(ValueError):
            p.save(self.tmp / "x.toml", backups=self.tmp / "b")
        self.assertFalse((self.tmp / "x.toml").exists())
        self.assertTrue(S.Placement(screens=["A", "B", "C"], order=[4]).problems())
        self.assertTrue(S.Placement(screens=["A", "B", "C"], order=[]).problems())
        self.assertEqual(S.Placement(screens=["A", "B", "C"], order=[1, 2, 3]).problems(), [])

    def test_backup_before_writing(self):
        out = self.tmp / "placement.toml"
        out.write_text(HIS_PLACEMENT.read_text())
        backup = S.Placement(screens=["A"], order=[1]).save(out, backups=self.tmp / "b")
        self.assertEqual(backup.read_text(), HIS_PLACEMENT.read_text())

    def test_changes_names_the_windows_that_move(self):
        # the design page's example: the middle screen's split moved up, from 8 to 4
        self.assertEqual(S.changes(S.HIS_ORDER, [1, 2, 3, 1, 2, 3, 2, 3, 1]), [4, 5, 6, 7, 8])


class LayoutFile(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_todays_file_with_only_the_mode_reads_with_todays_behaviour(self):
        f = self.tmp / "layout.toml"
        f.write_text('mode = "tiling"\n')
        self.assertEqual(S.Windows.load(f), S.Windows(mode="tiling", step=32, snap=True, tuck=True))

    def test_no_file_is_floating(self):
        self.assertEqual(S.Windows.load(self.tmp / "none.toml").mode, "floating")

    def test_round_trip(self):
        w = S.Windows(mode="tiling", step=48, snap=False, tuck=False)
        w.save(self.tmp / "layout.toml", backups=self.tmp / "b")
        self.assertEqual(S.Windows.load(self.tmp / "layout.toml"), w)
        self.assertEqual(w.step_name(), "Large")

    def test_nonsense_values_fall_back(self):
        f = self.tmp / "layout.toml"
        f.write_text('mode = "spiral"\nstep = 5000\nsnap = "yes"\n')
        self.assertEqual(S.Windows.load(f), S.Windows())


if __name__ == "__main__":
    unittest.main()
