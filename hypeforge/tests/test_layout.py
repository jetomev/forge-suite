"""The window mode: floating or tiling (D-130, Javier, 2026-12-07: "Can we make by default sway, have floating
windows … and in the Look settings have a way to switch to tiling? and also have an icon in the tray to switch
between tiling and floating")."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "applets/common"))

import hfmode  # noqa: E402
import hfplace  # noqa: E402
from hfsway import GET_TREE  # noqa: E402


def load(name, path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


lay = load("hf_layout", REPO / "applets/layout/hypeforge-layout")
lay.RECHECK = 0
# Never this computer's own settings: no file here = today's behaviour (step 32, snapping, tuck-away on).
hfmode.CONFIG = Path(tempfile.mkdtemp()) / "hypeforge/applets/layout.toml"


class FakeSway:
    def __init__(self, tree):
        self.tree, self.commands = tree, []

    def ask(self, kind, payload=""):
        return self.tree if kind == GET_TREE else []

    def run(self, *commands):
        self.commands.extend(commands)
        return [{"success": True}]


def win(i, kind="con", rect=(0, 0, 800, 600), marks=(), fullscreen=0, app_id="foot"):
    x, y, w, h = rect
    return {"id": i, "type": kind, "app_id": app_id, "pid": 1000 + i, "nodes": [], "floating_nodes": [],
            "marks": list(marks), "fullscreen_mode": fullscreen, "rect": {"x": x, "y": y, "width": w, "height": h}}


def tree(tiled=(), floating=(), scratch=(), ws_rect=(0, 30, 1920, 1050)):
    x, y, w, h = ws_rect
    ws = {"id": 100, "type": "workspace", "name": "1:Daily", "rect": {"x": x, "y": y, "width": w, "height": h},
          "nodes": list(tiled), "floating_nodes": list(floating)}
    sc = {"id": 99, "type": "workspace", "name": "__i3_scratch", "rect": {"x": 0, "y": 0, "width": 0, "height": 0},
          "nodes": [], "floating_nodes": list(scratch)}
    return {"id": 1, "type": "root", "nodes": [{"id": 2, "type": "output", "nodes": [sc, ws], "floating_nodes": []}],
            "floating_nodes": []}


class TheFile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "hypeforge/applets/layout.toml"

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_file_is_floating_the_default(self):
        self.assertEqual(hfmode.mode(self.path), "floating")

    def test_it_remembers_what_was_set(self):
        hfmode.set_mode("tiling", self.path)
        self.assertEqual(hfmode.mode(self.path), "tiling")
        hfmode.set_mode("floating", self.path)
        self.assertEqual(hfmode.mode(self.path), "floating")
        self.assertIn("# hypeForge · window mode", self.path.read_text(), "the file explains itself")

    def test_a_broken_or_unknown_file_reads_as_the_default(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("mode = [")
        self.assertEqual(hfmode.mode(self.path), "floating")
        self.path.write_text('mode = "sideways"\n')
        self.assertEqual(hfmode.mode(self.path), "floating")

    def test_an_unknown_mode_is_never_written(self):
        with self.assertRaises(ValueError):
            hfmode.set_mode("sideways", self.path)
        self.assertFalse(self.path.exists())


class WindowForgesOptions(unittest.TestCase):
    """windowForge's Floating page (windowForge D-1, Javier 2026-12-08: "for each, options based on what we
    are allowing them to do"): the step, snapping and tuck-away, kept in the mode's own file."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "layout.toml"

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_options_on_file_is_todays_behaviour(self):
        self.assertEqual(hfmode.options(self.path), {"step": 32, "snap": True, "tuck": True})
        self.path.write_text('mode = "tiling"\nstep = "big"\nsnap = 1\n')
        self.assertEqual(hfmode.options(self.path), {"step": 32, "snap": True, "tuck": True})

    def test_the_bars_switch_keeps_the_options(self):
        self.path.write_text('# windowForge wrote this\nmode = "floating"\n\nstep = 48\nsnap = false\ntuck = false\n')
        hfmode.set_mode("tiling", self.path)
        self.assertEqual(hfmode.mode(self.path), "tiling")
        self.assertEqual(hfmode.options(self.path), {"step": 48, "snap": False, "tuck": False})
        self.assertIn("# windowForge wrote this", self.path.read_text())

    def test_a_file_with_options_and_no_mode_gets_one(self):
        self.path.write_text("step = 24\n")
        hfmode.set_mode("tiling", self.path)
        self.assertEqual((hfmode.mode(self.path), hfmode.options(self.path)["step"]), ("tiling", 24))

    def test_the_step_sets_where_the_next_window_opens(self):
        ws = {"rect": {"x": 0, "y": 30, "width": 1920, "height": 1050}}
        before = {"x": 16, "y": 46}
        with mock.patch.object(lay.hfmode, "options", lambda: {"step": 48, "snap": True, "tuck": True}):
            x, y, _, _ = lay.spot(ws, before)
        self.assertEqual((x, y), (64, 94))

    def test_snapping_off_moves_the_focus_instead(self):
        t = tree(floating=[dict(win(5, "floating_con", rect=(100, 100, 800, 600)), focused=True)])
        sway = FakeSway(t)
        with mock.patch.object(lay.hfmode, "options", lambda: {"step": 32, "snap": False, "tuck": True}):
            self.assertEqual(lay.snap(sway, "left"), "focus left")


class NewWindows(unittest.TestCase):
    def float_new(self, t, con_id, mode="floating"):
        sway = FakeSway(t)
        with mock.patch.object(lay.hfmode, "mode", lambda: mode), mock.patch.object(lay, "SETTLE", 0):
            lay.float_new(sway, con_id)
        return sway.commands

    def test_the_first_one_opens_near_the_top_left_corner_under_the_bar_and_marked(self):
        """Javier, 2026-12-07: "They should open almost at the top left corner of the screen (over/under the bar)"."""
        cmds = self.float_new(tree(tiled=[win(7)]), 7)
        self.assertEqual(len(cmds), 1)
        # 60 % x 70 % of the workspace's 1920 x 1050; 16 px in from its corner (it starts 30 px down: the bar)
        self.assertEqual(cmds[0], "[con_id=7] floating enable, resize set width 1152 px height 735 px, "
                                  "move absolute position 16 px 46 px, mark --add _hf_float_7")

    def test_each_next_one_a_title_bar_down_and_right_of_the_one_before(self):
        """"they should open slightly bottom right of the top bar of the window opened before ... same way they do
        in window" """
        before = win(7, "floating_con", rect=(16, 46, 1152, 735), marks=["_hf_float_7"])
        cmds = self.float_new(tree(tiled=[win(8)], floating=[before]), 8)
        self.assertIn("move absolute position 48 px 78 px", cmds[0])

    def test_the_step_counts_from_the_title_bar_of_the_one_before(self):
        """Sway's rect starts under the title bar (VM, 2026-12-07: 60 px steps instead of 32)."""
        before = win(7, "floating_con", rect=(24, 52, 758, 514), marks=["_hf_float_7"])
        before["deco_rect"] = {"x": 16, "y": 16, "width": 758, "height": 28}
        cmds = self.float_new(tree(tiled=[win(8)], floating=[before]), 8)
        self.assertIn("move absolute position 56 px 56 px", cmds[0])

    def test_it_follows_the_one_before_even_after_it_was_moved(self):
        older = win(5, "floating_con", rect=(16, 46, 1152, 735), marks=["_hf_float_5"])
        moved = win(7, "floating_con", rect=(300, 100, 1152, 735), marks=["_hf_float_7"])   # dragged by hand
        cmds = self.float_new(tree(tiled=[win(8)], floating=[moved, older]), 8)
        self.assertIn("move absolute position 332 px 132 px", cmds[0], "the newest one, wherever it is now")

    def test_back_to_the_corner_when_the_next_step_runs_off_the_screen(self):
        low = win(7, "floating_con", rect=(16, 330, 1152, 735), marks=["_hf_float_7"])   # 362 + 735 > 30 + 1050
        cmds = self.float_new(tree(tiled=[win(8)], floating=[low]), 8)
        self.assertIn("move absolute position 16 px 46 px", cmds[0])

    def test_a_window_floated_for_its_own_reasons_isnt_the_one_before(self):
        dialog = win(9, "floating_con", rect=(500, 400, 300, 200))     # no mark: a dialog or a Window Rules tool
        cmds = self.float_new(tree(tiled=[win(10)], floating=[dialog]), 10)
        self.assertIn("move absolute position 16 px 46 px", cmds[0])

    def test_tiling_leaves_new_windows_to_placement(self):
        self.assertEqual(self.float_new(tree(tiled=[win(7)]), 7, mode="tiling"), [])

    def test_a_window_already_floating_keeps_its_own_size(self):
        """A dialog, or a Window Rules tool (the calculator, the sound pop-up) floated it first."""
        self.assertEqual(self.float_new(tree(floating=[win(7, "floating_con")]), 7), [])

    def test_full_screen_and_tucked_windows_are_left_alone(self):
        self.assertEqual(self.float_new(tree(tiled=[win(7, fullscreen=1)]), 7), [])
        self.assertEqual(self.float_new(tree(scratch=[win(7)]), 7), [])


class SnapToHalf(unittest.TestCase):
    """Javier, 2026-12-08, KDE Plasma's way: "Win+Up: Window tiles to the top half of the screen … Win+Down … the
    bottom half … Win+Left … the left half … Win+Right … the right half" (a floating window). Measured in the
    VM the same day: Sway's size and place both count the title bar, so the halves meet exactly."""

    def focused_tree(self, kind="floating_con", **kw):
        w = win(7, kind, **kw)
        w["focused"] = True
        return tree(floating=[w]) if kind == "floating_con" else tree(tiled=[w])

    def test_each_arrow_fills_its_half_of_the_free_room(self):
        want = {"left": (0, 30, 960, 1050), "right": (960, 30, 960, 1050),
                "up": (0, 30, 1920, 525), "down": (0, 555, 1920, 525)}
        for direction, (x, y, w, h) in want.items():
            with self.subTest(direction):
                sway = FakeSway(self.focused_tree())
                lay.snap(sway, direction)
                self.assertEqual(sway.commands, [f"[con_id=7] resize set width {w} px height {h} px, "
                                                 f"move absolute position {x} px {y} px"])

    def test_odd_sizes_leave_no_gap_between_the_halves(self):
        ws = {"rect": {"x": 8, "y": 8, "width": 1265, "height": 737}}
        lx, _, lw, _ = lay.half(ws, "left")
        rx, _, rw, _ = lay.half(ws, "right")
        self.assertEqual((lx + lw, rx + rw), (rx, 8 + 1265))
        _, ty, _, th = lay.half(ws, "up")
        by, bh = lay.half(ws, "down")[1::2]
        self.assertEqual((ty + th, by + bh), (by, 8 + 737))

    def test_any_floating_window_snaps_not_only_the_modes_own(self):
        sway = FakeSway(self.focused_tree())   # no _hf_float_ mark: a dialog, a hand float, a Forge app
        lay.snap(sway, "left")
        self.assertIn("resize set", sway.commands[0])

    def test_a_tiled_window_keeps_the_old_meaning(self):
        sway = FakeSway(self.focused_tree("con"))
        lay.snap(sway, "right")
        self.assertEqual(sway.commands, ["focus right"])

    def test_full_screen_is_left_alone(self):
        sway = FakeSway(self.focused_tree(fullscreen=1))
        lay.snap(sway, "up")
        self.assertEqual(sway.commands, ["focus up"])

    def test_nothing_focused_still_moves_the_focus(self):
        sway = FakeSway(tree())
        lay.snap(sway, "down")
        self.assertEqual(sway.commands, ["focus down"])

    def test_sway_binds_the_arrows_to_it_and_hjkl_stay_focus(self):
        cfg = (REPO / "sway/config").read_text()
        for key, direction in (("Left", "left"), ("Down", "down"), ("Up", "up"), ("Right", "right")):
            self.assertIn(f"bindsym $mod+{key} exec ~/Programs/forge-suite/hypeforge/applets/layout/hypeforge-layout "
                          f"snap {direction}", cfg)
            self.assertIn(f"bindsym $mod+${direction} focus {direction}", cfg)


class Switching(unittest.TestCase):
    def test_float_all_floats_each_tiled_window_where_it_is(self):
        t = tree(tiled=[win(1, rect=(0, 30, 960, 1050)), win(2, rect=(960, 30, 960, 1050))])
        sway = FakeSway(t)
        self.assertEqual(lay.float_all(sway), 2)
        self.assertIn("[con_id=1] floating enable, resize set width 960 px height 1050 px, "
                      "move absolute position 0 px 30 px, mark --add _hf_float_1", sway.commands)
        self.assertIn("move absolute position 960 px 30 px", sway.commands[1])

    def test_tabs_sharing_a_place_get_a_step_each(self):
        t = tree(tiled=[win(1, rect=(0, 30, 960, 1050)), win(2, rect=(0, 30, 960, 1050))])
        sway = FakeSway(t)
        lay.float_all(sway)
        self.assertIn("move absolute position 0 px 30 px", sway.commands[0])
        self.assertIn("move absolute position 32 px 62 px", sway.commands[1])

    def test_float_all_skips_full_screen_and_tucked(self):
        sway = FakeSway(tree(tiled=[win(1, fullscreen=1)], scratch=[win(2)]))
        self.assertEqual(lay.float_all(sway), 0)
        self.assertEqual(sway.commands, [])

    def test_tile_all_brings_back_only_what_the_mode_floated(self):
        t = tree(floating=[win(1, "floating_con", marks=["_hf_float_1"]),   # ours
                           win(2, "floating_con"),                          # a dialog, a rule, a hand float
                           ], scratch=[win(3, "floating_con", marks=["_hf_float_3"])])   # tucked: stays tucked
        sway = FakeSway(t)
        self.assertEqual(lay.tile_all(sway), 1)
        self.assertEqual(sway.commands, ["[con_id=1] floating disable, unmark _hf_float_1"])


class FoundInTheVM(unittest.TestCase):
    """Two faults Claude's own run in the VM found (2026-12-07), before Javier's test."""

    def test_every_window_gets_its_own_mark(self):
        """A Sway mark is on one window at a time: one shared name left only the last window marked, and a
        switch to tiling left the others floating."""
        t = tree(tiled=[win(1, rect=(0, 30, 960, 1050)), win(2, rect=(960, 30, 960, 1050))])
        sway = FakeSway(t)
        lay.float_all(sway)
        self.assertIn("mark --add _hf_float_1", sway.commands[0])
        self.assertIn("mark --add _hf_float_2", sway.commands[1])

    def test_all_windows_float_in_one_message(self):
        """One message per window let the still-tiled ones stretch in between; a terminal then answered the
        stretched size after its new one was set, and came back full width."""
        class Counting(FakeSway):
            def __init__(self, tree):
                super().__init__(tree)
                self.messages = 0

            def run(self, *commands):
                self.messages += 1
                return super().run(*commands)

        sway = Counting(tree(tiled=[win(1, rect=(0, 30, 960, 1050)), win(2, rect=(960, 30, 960, 1050))]))
        lay.float_all(sway)
        self.assertEqual(sway.messages, 1, "the windows float together; the fake tree has them still tiled, "
                                           "so the recheck has nothing to place again")

    def test_a_size_that_drifted_is_put_back(self):
        drifted = tree(floating=[win(2, "floating_con", rect=(960, 30, 1920, 1050), marks=["_hf_float_2"])])
        sway = FakeSway(drifted)
        lay.recheck(sway, {2: (960, 30, 960, 1050)})
        self.assertEqual(sway.commands, ["[con_id=2] resize set width 960 px height 1050 px, "
                                         "move absolute position 960 px 30 px"])


class TheTitleBarStaysOnScreen(unittest.TestCase):
    def test_each_window_is_placed_again_once_its_title_bar_is_there(self):
        """VM, 2026-12-07: the title bar arrived after the move and grew upward, off the top of the screen."""
        now = tree(floating=[win(8, "floating_con", rect=(24, 25, 758, 514), marks=["_hf_float_8"])])
        sway = FakeSway(now)
        lay.recheck(sway, {8: (24, 24, 758, 514)})
        self.assertEqual(sway.commands, ["[con_id=8] move absolute position 24 px 24 px"], "size kept: only the place")


class TheButton(unittest.TestCase):
    def bar(self, mode):
        with mock.patch.object(lay.hfmode, "mode", lambda: mode), mock.patch("builtins.print") as out:
            lay.bar()
        return json.loads(out.call_args[0][0])

    def test_it_shows_the_mode_and_says_what_a_click_does(self):
        b = self.bar("floating")
        self.assertEqual((b["text"], b["class"]), ("\U000f05b2", "floating"))
        self.assertIn("Click: switch to tiling", b["tooltip"])
        b = self.bar("tiling")
        self.assertEqual((b["text"], b["class"]), ("\U000f0570", "tiling"))
        self.assertIn("Click: switch to floating", b["tooltip"])

    def test_it_sits_in_the_volume_network_group_and_the_shared_piece_defines_it(self):
        """Javier, 2026-12-08: "where is the icon on the tray for switching? part of the audio/network combo?" —
        it was behind Windows 11's hidden-icons arrow; his pick: inside that group, beside Bluetooth."""
        def strip(t):
            return json.loads(re.sub(r"(?m)^\s*//.*$", "", t))
        mods = strip((REPO / "sway/waybar/modules.jsonc").read_text())
        piece = mods["custom/layout"]
        self.assertEqual(piece["signal"], lay.BAR_SIGNAL)
        self.assertIn("hypeforge-layout toggle", piece["on-click"])
        self.assertIn("sig16-layout", piece["exec"], "the kept answer is thrown away on the same signal")
        self.assertEqual(mods["group/quick"]["modules"][0], "custom/layout")
        bars = [REPO / "sway/waybar/config.jsonc"] + sorted(REPO.glob("styles/*/bar/config.jsonc"))
        self.assertEqual(len(bars), 7, "Classic's bar and the six styles' own")
        for bar in bars:
            text = bar.read_text()
            self.assertNotIn('"custom/layout"', text, f"{bar}: placed a second time, outside the group")
            self.assertIn('"group/quick"', text, bar)
        for css in [REPO / "sway/waybar/style.css"] + sorted(REPO.glob("styles/*/bar/style.css")):
            rules = re.findall(r"([^{}]+)\{[^}]*\}", re.sub(r"/\*.*?\*/", "", css.read_text(), flags=re.S))
            for sel in rules:   # dressed like its neighbours: every rule naming Bluetooth names it too
                if re.search(r"#bluetooth(?![\w.-])", sel) and "#bluetooth {" not in sel + "{":
                    self.assertRegex(sel, r"#custom-layout(?![\w-])", f"{css}: {sel.strip()[:80]}")

    def test_no_other_piece_uses_its_signal(self):
        used = re.findall(r'"signal":\s*(\d+)', (REPO / "sway/waybar/modules.jsonc").read_text())
        for bar in REPO.glob("styles/*/bar/config.jsonc"):
            used += re.findall(r'"signal":\s*(\d+)', bar.read_text())
        self.assertEqual(used.count(str(lay.BAR_SIGNAL)), 1)


class PlacementStepsAside(unittest.TestCase):
    def test_in_the_floating_mode_placement_does_nothing(self):
        sway = FakeSway(tree(tiled=[win(42)]))
        with mock.patch.object(hfplace, "mode", lambda: "floating"):
            hfplace.place(sway, ["DP-3"], [(0, "fill")], 42)
        self.assertEqual(sway.commands, [])

    def test_the_watcher_starts_at_login(self):
        conf = (REPO / "sway/config").read_text()
        self.assertIn("hypeforge-watch layout ~/Programs/forge-suite/hypeforge/applets/layout/hypeforge-layout watch",
                      conf)


if __name__ == "__main__":
    unittest.main()
