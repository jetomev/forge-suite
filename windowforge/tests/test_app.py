"""windowForge's pages, driven headless (Textual's Pilot) with live=False: nothing is written or switched."""

from __future__ import annotations

import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from windowforge.app import SaveDialog, ScreenPicture, TilingView, WindowForgeApp
from windowforge.settings import HIS_ORDER, WHOLE, Placement, Windows, tidy_edit
from windowforge.picture import fill, free_spots, spot_at

SCREENS = ["DP-3", "DP-2", "DP-1"]
HFPLACE = Path(__file__).resolve().parents[2] / "hypeforge/applets/common"


def run(coro):
    return asyncio.run(coro)


class FakeHands:
    def __init__(self):
        self.calls = []

    def switch_mode(self, mode):
        self.calls.append(("mode", mode))
        return True, "done"

    def reload_placement(self):
        self.calls.append(("reload",))
        return True, "done"

    def monitors(self):
        return list(SCREENS)


class Pages(unittest.TestCase):
    def make(self, **kw):
        return WindowForgeApp(Windows(), Placement(screens=list(SCREENS)), live=False, hands=FakeHands(), **kw)

    def test_the_menu(self):
        app = self.make()
        self.assertEqual([m["title"] for m in app.MENU], ["Mode", "Floating", "Tiling", "Help", "Quit"])

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.press("3")
                await pilot.pause()
                self.assertTrue(app.query_one("#sec-tiling").display)
                self.assertTrue(app.query_one(ScreenPicture).has_focus, "the drawing takes the keys at once")
                await pilot.press("escape", "f")
                await pilot.pause()
        run(go())

    def test_mode_acts_at_once(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.pause()
                app.query_one("#wf-mode").set_value("tiling")
                await pilot.pause()
                self.assertEqual(app.session.windows.mode, "tiling")
                self.assertEqual(app.session.change_count, 0, "no Save needed")
        run(go())

    def test_floating_options_act_at_once(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.press("2")
                await pilot.pause()
                app.query_one("#wf-step").set_value("Large")
                await pilot.pause()
                await pilot.press("o")
                await pilot.pause()
                self.assertEqual((app.session.windows.step, app.session.windows.snap), (48, False))
                self.assertEqual(app.session.change_count, 0)
        run(go())

    def drive(self, steps, size=(100, 30)):
        """Open the Tiling page, then steps(app, pilot)."""
        app = self.make()

        async def go():
            async with app.run_test(size=size) as pilot:
                await pilot.press("3")
                await pilot.pause()
                await steps(app, pilot)
        run(go())

    def test_javiers_own_example_in_three_clicks(self):
        """24 Dec: window 1 full on the middle screen, window 2 to its right."""
        async def steps(app, pilot):
            await pilot.click("#wf-over")
            await pilot.pause()
            for click in ("#wf-screen-1", "#wf-spot-0", "#wf-spot-1"):
                await pilot.click(click)
                await pilot.pause()
            p = app.session.pending
            self.assertEqual(p.order, [(1, WHOLE), (1, "top-right")])
            self.assertEqual(fill(p.order, 1), {(0, 0): 1, (1, 0): 1, (0, 1): 2, (1, 1): 2})
            self.assertEqual(p.problems(), [])
            await pilot.press("f10")
            await pilot.pause()
            self.assertIsInstance(app.screen, SaveDialog, "Save is a pop-up with the screens")
            await pilot.press("enter")
            await pilot.pause()
            await pilot.pause()
            self.assertEqual(app.session.change_count, 0)
        self.drive(steps)

    def test_a_click_on_the_drawing_adds_the_window_there(self):
        async def steps(app, pilot):
            await pilot.press("x")
            await pilot.click("#wf-screen-3")
            await pilot.click("#wf-picture", offset=(10, 4))        # whole screen
            await pilot.pause()
            await pilot.click("#wf-picture", offset=(10, 4))        # its left half
            await pilot.pause()
            await pilot.click("#wf-picture", offset=(50, 8))        # the bottom right
            await pilot.pause()
            self.assertEqual(app.session.pending.order, [(3, WHOLE), (3, "top-left"), (3, "bottom-right")])
        self.drive(steps)

    def test_the_keys_do_it_too_and_a_full_screen_takes_no_more(self):
        async def steps(app, pilot):
            await pilot.press("x", "enter", "right", "enter")       # whole, then Below
            await pilot.pause()
            self.assertEqual(app.session.pending.order, [(1, WHOLE), (1, "bottom-right")])
            await pilot.press("enter", "enter", "enter", "enter")
            await pilot.pause()
            self.assertEqual(len(app.session.pending.order), 4)
            self.assertIn("full", str(app.query_one("#wf-where").render()))
            self.assertFalse(app.query_one("#wf-spot-0").display)
        self.drive(steps)

    def test_undo_clear_and_back_to_saved(self):
        async def steps(app, pilot):
            view, p = app.query_one(TilingView), app.session.pending
            await pilot.click("#wf-clear")
            await pilot.pause()
            self.assertEqual(p.order, [x for x in HIS_ORDER if x[0] != 1])
            await pilot.press("n")                                  # another screen, then undo: back to the first
            await pilot.click("#wf-undo")
            await pilot.pause()
            self.assertEqual((p.order, view.on_screen), (HIS_ORDER, 1))
            await pilot.press("x", "r")
            await pilot.pause()
            self.assertEqual(app.session.pending.order, HIS_ORDER)
            self.assertEqual((app.session.change_count, view.history), (0, []))
        self.drive(steps)

    def test_an_empty_order_is_not_saved(self):
        async def steps(app, pilot):
            await pilot.press("x", "f10")
            await pilot.pause()
            self.assertEqual(len(app.screen_stack), 1)
        self.drive(steps)

    def test_every_button_shows_its_words_in_a_narrow_pane(self):
        async def steps(app, pilot):
            await pilot.press("x", "enter", "enter")                # the longest words: Top left, Bottom right
            await pilot.pause()
            for b in app.query_one(TilingView).query("Button"):
                if b.display:
                    self.assertGreaterEqual(b.region.width, len(str(b.label)), str(b.label))
                    self.assertLessEqual(b.region.right, 58, str(b.label))
            await pilot.press("1")
            await pilot.pause()
            self.assertLessEqual(app.query_one("#wf-mode").region.right, 58)
        self.drive(steps, size=(58, 30))

    def test_quit_asks_when_something_is_not_saved(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.press("3", "x")
                await pilot.pause()
                await pilot.press("ctrl+q")
                await pilot.pause()
                self.assertEqual(len(app.screen_stack), 2)
                await pilot.press("escape")
                await pilot.pause()
        run(go())

    def test_inside_hypeforge_settings_there_is_no_quit(self):
        app = self.make(hypeforge=True)
        self.assertNotIn("quit", [m["id"] for m in app.MENU])

    def test_everything_fits_100_columns(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                for key in ("1", "2", "3"):
                    await pilot.press("escape", key)
                    await pilot.pause()
                    for w in app.screen.query("Button, Static"):
                        if w.display and w.region.width:
                            self.assertLessEqual(w.region.right, 100, f"{key}: {w}")
                await pilot.press("enter", "f10")
                await pilot.pause()
                for w in app.screen.query("Button, Static"):
                    if w.display and w.region.width:
                        self.assertLessEqual(w.region.right, 100, f"save: {w}")
        run(go())


class Rules(unittest.TestCase):
    def test_tidy_edit_swaps_whole_and_quarter(self):
        o = [(1, "top-right"), (1, WHOLE)]
        self.assertEqual(tidy_edit(o), [(1, WHOLE), (1, "top-right")])

    @unittest.skipUnless((HFPLACE / "hfplace.py").is_file(), "hypeForge's folder isn't beside this one")
    def test_every_spot_offered_is_one_placement_follows(self):
        """Every way of filling a screen: each spot offered gives the new window a place, never a tab."""
        import sys
        sys.path.insert(0, str(HFPLACE))
        import hfplace
        todo, full = [[]], 0
        while todo:
            o = todo.pop()
            spots = free_spots(o, 1)
            self.assertEqual(not spots, len(o) == 4)
            full += not spots
            for _words, spot in spots:
                new = o + [(1, spot)]
                self.assertEqual(hfplace.tidy(new), new)
                self.assertEqual(set(fill(new, 1).values()), set(range(1, len(new) + 1)))
                todo.append(new)
        self.assertGreater(full, 6)

    def test_the_pointer_finds_the_spot(self):
        two = free_spots([(1, WHOLE)], 1)
        self.assertEqual([two[spot_at(two, x, y)][0] for x, y in ((.2, .3), (.8, .3), (.5, .9))],
                         ["Left", "Right", "Below"])
        three = free_spots([(1, WHOLE), (1, "top-right")], 1)
        self.assertIsNone(spot_at(three, .9, .1), "window 2 was put there")

    def test_his_order_draws_as_his_screens(self):
        self.assertEqual(set(fill(HIS_ORDER, 2).values()), {2, 4, 6})
        self.assertEqual(fill(HIS_ORDER, 1)[(0, 0)], 1)


class FollowsTheBar(unittest.TestCase):
    """The bar's button writes the same file: an open page follows it, and never writes the old mode back."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.file = root / "layout.toml"
        self.file.write_text('mode = "floating"\n')
        real_save = Windows.save
        for p in (mock.patch("windowforge.settings.APPLETS", root),
                  mock.patch.object(Windows, "save", lambda w: real_save(w, self.file, root / "backups"))):
            p.start()
            self.addCleanup(p.stop)

    def live_app(self):
        return WindowForgeApp(Windows.load(), Placement(screens=list(SCREENS)), live=True, hands=FakeHands())

    def test_a_click_on_the_bar_s_button_shows_on_the_open_page(self):
        app = self.live_app()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.pause()
                self.file.write_text('mode = "tiling"\nstep = 48\n')
                await pilot.pause(2.5)
                self.assertEqual(app.query_one("#wf-mode").value, "tiling")
                self.assertIn("Tiling windows", str(app.query_one("#wf-now").render()))
                self.assertEqual(app.query_one("#wf-step").value, "Large")
                self.assertEqual(app.hands.calls, [], "it follows; it switches nothing itself")
        run(go())

    def test_a_floating_option_never_writes_the_old_mode_back(self):
        app = self.live_app()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.pause()
                self.file.write_text('mode = "tiling"\n')       # the bar, a moment ago
                app.set_floating(step=48)
                await pilot.pause()
                self.assertEqual((Windows.load().mode, Windows.load().step), ("tiling", 48))
        run(go())


if __name__ == "__main__":
    unittest.main()
