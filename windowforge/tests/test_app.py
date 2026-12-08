"""windowForge's pages, driven headless (Textual's Pilot) with live=False: nothing is written or switched."""

from __future__ import annotations

import asyncio
import unittest

from windowforge.app import OrderList, SaveDialog, WindowForgeApp
from windowforge.settings import HIS_ORDER, WHOLE, Placement, Windows, tidy_edit
from windowforge.picture import fill

SCREENS = ["DP-3", "DP-2", "DP-1"]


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
                self.assertTrue(app.query_one(OrderList).has_focus, "the order list takes the keys at once")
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

    def test_order_keys_and_save_pop_up(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.press("3")
                await pilot.pause()
                await pilot.press("a")                   # a 10th window, on screen 1 (the picked one's)
                await pilot.pause()
                p = app.session.pending
                self.assertEqual(p.order[-1], (1, "top-left"))
                await pilot.press("space")               # the next free quarter: bottom left
                await pilot.pause()
                self.assertEqual(p.order[-1], (1, "bottom-left"))
                await pilot.press("plus")                # earlier than window 9
                await pilot.pause()
                self.assertEqual(p.order[-2], (1, "bottom-left"))
                self.assertGreater(app.session.change_count, 0)
                self.assertEqual(p.problems(), [])
                await pilot.press("f10")
                await pilot.pause()
                self.assertIsInstance(app.screen, SaveDialog, "Save is a pop-up with the screens")
                await pilot.press("enter")
                await pilot.pause()
                await pilot.pause()
                self.assertEqual(app.session.change_count, 0)
        run(go())

    def test_back_to_saved_order(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.press("3")
                await pilot.pause()
                await pilot.press("d", "d")
                await pilot.pause()
                self.assertEqual(len(app.session.pending.order), 7)
                await pilot.press("r")
                await pilot.pause()
                self.assertEqual(app.session.pending.order, HIS_ORDER)
                self.assertEqual(app.session.change_count, 0)
        run(go())

    def test_moving_a_screen_first_window_down_keeps_it_right(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.press("3")
                await pilot.pause()
                await pilot.press("right")               # window 1 from screen 1 to screen 2
                await pilot.pause()
                o = app.session.pending.order
                self.assertEqual(o[0][0], 2)
                self.assertEqual(o[0][1], WHOLE, "first on screen 2 now")
                self.assertEqual(app.session.pending.problems(), [])
        run(go())

    def test_quit_asks_when_something_is_not_saved(self):
        app = self.make()

        async def go():
            async with app.run_test(size=(100, 30)) as pilot:
                await pilot.press("3", "d")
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
                await pilot.press("a", "f10")
                await pilot.pause()
                for w in app.screen.query("Button, Static"):
                    if w.display and w.region.width:
                        self.assertLessEqual(w.region.right, 100, f"save: {w}")
        run(go())


class Rules(unittest.TestCase):
    def test_tidy_edit_swaps_whole_and_quarter(self):
        o = [(1, "top-right"), (1, WHOLE)]
        self.assertEqual(tidy_edit(o), [(1, WHOLE), (1, "top-right")])

    def test_his_order_draws_as_his_screens(self):
        self.assertEqual(set(fill(HIS_ORDER, 2).values()), {2, 4, 6})
        self.assertEqual(fill(HIS_ORDER, 1)[(0, 0)], 1)


if __name__ == "__main__":
    unittest.main()
