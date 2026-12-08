"""windowForge D-3, D-4 (Javier, 2026-12-08): every screen is 2x2, and the fill order names each
window's screen and quarter.

His rule: "1. Solo window - full screen 2. Solo window: if next window is to the top-left, or top-right
it pushes the solo window to the opposite side right or left, and both fill right or left top to bottom.
3. Solo window: next window is to the bottom-left or bottom-right it pushes the solo window to the top
and the new one opens on the bottom … 4. Next ones, well they open where they go, and they push their
respective neighbor right or left."

The old spot names (fill · right · under-right) keep working and mean the same places as before:
whole · top right · bottom right.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "applets/common"))
import hfplace  # noqa: E402

hfplace.mode = lambda: "tiling"   # Placement only works in the tiling mode (D-130)

NEW = 42
MARK = hfplace.MARK


def win(i):
    return {"id": i, "type": "con", "nodes": [], "floating_nodes": [], "marks": []}


def box(layout, *kids):
    return {"id": 900 + len(str(kids)) % 97, "type": "con", "layout": layout, "nodes": list(kids), "floating_nodes": []}


def screen(layout, *kids):
    """One screen showing workspace 1:Daily; the new window (42) sits where Sway first put it."""
    ws = {"id": 100, "type": "workspace", "name": "1:Daily", "layout": layout,
          "nodes": list(kids) + [win(NEW)], "floating_nodes": []}
    return {"id": 1, "type": "root", "nodes": [ws], "floating_nodes": []}


class FakeSway:
    def __init__(self, tree):
        self.tree, self.commands = tree, []

    def ask(self, kind, payload=""):
        from hfsway import GET_TREE
        return self.tree if kind == GET_TREE else [{"output": "DP-3", "name": "1:Daily", "visible": True}]

    def run(self, *commands):
        self.commands.extend(commands)
        return [{"success": True}]


def placed(tree, order):
    sway = FakeSway(tree)
    hfplace.place(sway, ["DP-3"], order, NEW, focus=False)
    return sway.commands


def moved_next_to(commands, anchor):
    return (f"[con_id={anchor}] mark --add {MARK}" in commands
            and f"[con_id={NEW}] move container to mark {MARK}" in commands)


class TheSecondWindow(unittest.TestCase):
    """One window alone on the screen: where the second one goes decides the split."""

    def test_to_the_top_left_the_screen_splits_left_right_and_the_first_moves_right(self):
        c = placed(screen("splith", win(1)), [(0, "whole"), (0, "top-left")])
        self.assertIn("[con_id=1] split h", c)
        self.assertTrue(moved_next_to(c, 1), c)
        self.assertEqual(c[-1], f"[con_id={NEW}] move left", "the new one takes the left side")

    def test_to_the_top_right_the_new_one_takes_the_right_side(self):
        c = placed(screen("splith", win(1)), [(0, "whole"), (0, "top-right")])
        self.assertIn("[con_id=1] split h", c)
        self.assertTrue(moved_next_to(c, 1), c)
        self.assertNotIn(f"[con_id={NEW}] move left", c)

    def test_to_a_bottom_quarter_the_screen_splits_top_bottom_and_the_first_moves_up(self):
        for q in ("bottom-left", "bottom-right"):
            c = placed(screen("splith", win(1)), [(0, "whole"), (0, q)])
            self.assertIn("[con_id=1] split v", c, q)
            self.assertTrue(moved_next_to(c, 1), c)
            self.assertFalse([x for x in c if x.endswith(("move up", "move left"))], f"{q}: the new one stays below")


class LaterWindows(unittest.TestCase):
    """After that each one takes its quarter and pushes the window covering it to the other half."""

    COLUMNS = [(0, "whole"), (0, "top-left")]           # 2 on the left, 1 pushed to the right
    ROWS = [(0, "whole"), (0, "bottom-right")]          # 1 on top, 2 below

    def test_columns_bottom_left_splits_the_left_column_new_one_below(self):
        c = placed(screen("splith", win(2), win(1)), self.COLUMNS + [(0, "bottom-left")])
        self.assertIn("[con_id=2] split v", c)
        self.assertTrue(moved_next_to(c, 2), c)
        self.assertNotIn(f"[con_id={NEW}] move up", c)

    def test_columns_top_right_splits_the_right_column_new_one_on_top(self):
        c = placed(screen("splith", win(2), win(1)), self.COLUMNS + [(0, "top-right")])
        self.assertIn("[con_id=1] split v", c)
        self.assertTrue(moved_next_to(c, 1), c)
        self.assertEqual(c[-1], f"[con_id={NEW}] move up", "window 1 is pushed to the bottom right")

    def test_rows_bottom_left_splits_the_bottom_row_new_one_on_the_left(self):
        c = placed(screen("splitv", win(1), win(2)), self.ROWS + [(0, "bottom-left")])
        self.assertIn("[con_id=2] split h", c)
        self.assertTrue(moved_next_to(c, 2), c)
        self.assertEqual(c[-1], f"[con_id={NEW}] move left")

    def test_rows_top_right_splits_the_top_row_new_one_on_the_right(self):
        c = placed(screen("splitv", win(1), win(2)), self.ROWS + [(0, "top-right")])
        self.assertIn("[con_id=1] split h", c)
        self.assertTrue(moved_next_to(c, 1), c)
        self.assertNotIn(f"[con_id={NEW}] move left", c)

    def test_the_fourth_splits_the_last_half_left(self):
        # columns, then bottom-left: [ v[2, 3], 1 ] — top-right splits window 1's column
        tree = screen("splith", box("splitv", win(2), win(3)), win(1))
        c = placed(tree, self.COLUMNS + [(0, "bottom-left"), (0, "top-right")])
        self.assertIn("[con_id=1] split v", c)
        self.assertTrue(moved_next_to(c, 1), c)

    def test_the_screens_count_decides_the_entry_not_its_place_in_the_list(self):
        # Two windows on the screen: the third entry for this screen is next, whatever its quarter.
        tree = screen("splith", win(2), win(1))
        c = placed(tree, self.COLUMNS + [(0, "top-right"), (0, "bottom-left")])
        self.assertIn("[con_id=1] split v", c, "top-right is the screen's third entry: it goes first")


class EveryQuarterTaken(unittest.TestCase):
    def test_the_next_window_joins_the_first_entrys_leftover_quarter_as_a_tab(self):
        order = [(0, "whole"), (0, "top-left"), (0, "bottom-left"), (0, "top-right")]
        tree = screen("splith", box("splitv", win(2), win(3)), box("splitv", win(4), win(1)))
        c = placed(tree, order)
        self.assertIn("[con_id=1] layout tabbed", c, "round again: entry 1 = window 1, in the bottom right left over")
        self.assertTrue(moved_next_to(c, 1), c)


class OldSpotNames(unittest.TestCase):
    def test_the_old_names_mean_the_same_places(self):
        c = placed(screen("splith", win(1)), [(0, "fill"), (0, "right")])
        self.assertIn("[con_id=1] split h", c)
        self.assertNotIn(f"[con_id={NEW}] move left", c)
        c = placed(screen("splith", win(1), win(2)), [(0, "fill"), (0, "right"), (0, "under-right")])
        self.assertIn("[con_id=2] split v", c, "under-right = below the right-hand window")


class TheFile(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "placement.toml"
            p.write_text(text)
            old, hfplace.CONFIG = hfplace.CONFIG, p
            try:
                return hfplace.load()
            finally:
                hfplace.CONFIG = old

    def test_quarters_and_old_names_both_read(self):
        _, _, order = self.load('enabled = true\nscreens = ["DP-3"]\norder = [\n'
                                ' { screen = 1, spot = "whole" }, { screen = 2, spot = "fill" },\n'
                                ' { screen = 1, spot = "bottom-left" }, { screen = 2, spot = "under-right" },\n'
                                ' { screen = 2, spot = "right" }]\n')
        self.assertEqual(order, [(0, "whole"), (1, "whole"), (0, "bottom-left"), (1, "bottom-right"), (1, "top-right")])

    def test_rows_placement_could_never_use_are_dropped(self):
        _, _, order = self.load('enabled = true\nscreens = ["DP-3"]\norder = [\n'
                                ' { screen = 1, spot = "top-left" },\n'          # a screen's first is its whole
                                ' { screen = 1, spot = "top-left" },\n'
                                ' { screen = 1, spot = "top-left" },\n'          # the same quarter twice
                                ' { screen = 1, spot = "bottom-left" }, { screen = 1, spot = "top-right" },\n'
                                ' { screen = 1, spot = "bottom-right" },\n'      # a fifth on one screen
                                ' { screen = 1, spot = "middle" }]\n')           # not a quarter
        self.assertEqual(order, [(0, "whole"), (0, "top-left"), (0, "bottom-left"), (0, "top-right")])


if __name__ == "__main__":
    unittest.main()
