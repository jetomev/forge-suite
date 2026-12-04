"""bitlaForge 1.2.0's three planned features, headless, with a stand-in miner,
so nothing is ever mined and nothing leaves this computer:

* #115 checking the pool on save: one connection, only with the switch on;
* #116 starting again after the miner stopped by itself: opt-in, at most 3
  times, never for mining the user didn't start;
* #117 saved setups: kept under a name, switched with U, reviewed and backed up.

Run: python -m unittest discover tests"""

from __future__ import annotations

import socket
import threading
import unittest

from bitlaforge import backups, pools
from bitlaforge.settings import Config

from test_screens import CONFIG, WALLET, Base, alive

# a stand-in that starts, then dies after a moment: "it stopped by itself"
DIES = r'''#!/usr/bin/env python3
import sys, time
if "--version" in sys.argv:
    print("cpuminer 2.5.1 (stand-in)"); sys.exit(0)
sys.stderr.write("[2026-12-02 12:00:00] 2 miner threads started, using 'sha256d' algorithm.\n")
sys.stderr.flush()
time.sleep(0.4)
sys.exit(1)
'''


class Listener:
    """A local port that accepts connections and counts them: the 'pool'."""

    def __init__(self):
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen()
        self.port = self.sock.getsockname()[1]
        self.count = 0
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        while True:
            try:
                c, _ = self.sock.accept()
            except OSError:
                return
            self.count += 1
            c.close()

    def close(self):
        self.sock.close()


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class PoolCheck(Base):
    def setUp(self):
        super().setUp()
        self.pool = Listener()

    def tearDown(self):
        self.pool.close()
        super().tearDown()

    def test_reachable_says_why_in_plain_words(self):
        self.assertEqual(pools.reachable(f"127.0.0.1:{self.pool.port}"), "")
        self.assertIn("nothing is listening", pools.reachable(f"127.0.0.1:{free_port()}"))
        self.assertIn("port", pools.reachable("no-port-here"))

    def test_the_switch_is_off_by_default(self):
        self.assertFalse(Config.load(self.cfg).value("pool_check"))

    async def _save_pool(self, cfg_text: str, port: int):
        app = self.app(cfg_text)
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            app.config.set("pool", f"127.0.0.1:{port}")
            app.action_save()
            await pilot.pause(1.0)
            on_screen = type(app.screen).__name__
            review = app.screen.query_one("#review-body").render() if on_screen == "ReviewDialog" else ""
            if on_screen == "ReviewDialog":
                await pilot.click("#save")
                await pilot.pause(0.5)
        return app, on_screen, str(review)

    async def test_off_no_connection_is_made(self):
        app, on_screen, _ = await self._save_pool(CONFIG, self.pool.port)
        self.assertEqual(on_screen, "ReviewDialog")
        self.assertEqual(self.pool.count, 0, "the pool was contacted with the switch off")
        self.assertEqual(app.pool_checked, "")

    async def test_on_a_pool_that_answers_is_said_in_the_review(self):
        app, on_screen, review = await self._save_pool(CONFIG + "pool_check = true\n", self.pool.port)
        self.assertEqual(on_screen, "ReviewDialog")
        self.assertEqual(self.pool.count, 1, "exactly one connection")
        self.assertEqual(app.pool_checked, "ok")
        self.assertIn("answered", review)
        self.assertIn(f'pool = "stratum+tcp://127.0.0.1:{self.pool.port}"', self.cfg.read_text())

    async def _turn_on(self, port: int):
        """The pool is saved already; only the switch is turned on (F-1, Javier's test, 12/04/2026)."""
        app = self.app(CONFIG.replace("solo.ckpool.org:3333", f"127.0.0.1:{port}"))
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            app.config.set("pool_check", True)
            app.action_save()
            await pilot.pause(1.0)
            review = str(app.screen.query_one("#review-body").render())
        return app, review

    async def test_turning_it_on_checks_the_pool_already_saved(self):
        app, review = await self._turn_on(free_port())
        self.assertIn("didn't answer", review)
        app, review = await self._turn_on(self.pool.port)
        self.assertEqual(app.pool_checked, "ok")
        self.assertEqual(self.pool.count, 1, "exactly one connection")

    async def test_on_a_pool_that_doesnt_answer_can_still_be_saved(self):
        port = free_port()
        app, on_screen, review = await self._save_pool(CONFIG + "pool_check = true\n", port)
        self.assertEqual(on_screen, "ReviewDialog")
        self.assertIn("nothing is listening", app.pool_checked)
        self.assertIn("didn't answer", review)
        self.assertIn(f'pool = "stratum+tcp://127.0.0.1:{port}"', self.cfg.read_text())


class StartAgain(Base):
    def setUp(self):
        super().setUp()
        (self.dir / "bin" / "minerd").write_text(DIES)

    def app(self, text=None):
        a = super().app(text)
        a.restart_delay = 0.3
        return a

    async def test_off_by_default_it_stays_stopped(self):
        app = self.app()
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            await pilot.press("m")
            self.assertTrue(await self.until(pilot, lambda: len(app.mined) == 1))
            await pilot.pause(1.0)
            self.assertFalse(app.miner.running)
            self.assertEqual(app.restarts, 0)
            self.assertEqual(len(app.mined), 1)

    async def test_on_it_starts_again_at_most_three_times(self):
        app = self.app(CONFIG + "auto_restart = true\n")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            await pilot.press("m")
            self.assertTrue(await self.until(pilot, lambda: len(app.mined) == 4, 15),
                            f"expected 1 start + 3 restarts, got {len(app.mined)}")
            await pilot.pause(1.5)
            self.assertEqual(len(app.mined), 4, "it went past the limit")
            self.assertEqual(app.restarts, 3)
            self.assertFalse(app.miner.running)
            self.assertFalse(app.restart_waiting)
            # pressing start again is the user's choice, and resets the count
            await pilot.press("m")
            self.assertTrue(await self.until(pilot, lambda: len(app.mined) >= 5, 5))
            self.assertLessEqual(app.restarts, 1)
            app._user_mining = False
            app._cancel_restart()

    async def test_m_calls_a_waiting_restart_off(self):
        app = self.app(CONFIG + "auto_restart = true\n")
        app.restart_delay = 2.0
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            await pilot.press("m")
            self.assertTrue(await self.until(pilot, lambda: app.restart_waiting, 5))
            await pilot.press("m")
            await pilot.pause(2.5)
            self.assertFalse(app.miner.running, "it started after being called off")
            self.assertEqual(len(app.mined), 1)

    async def test_stopped_by_the_user_is_never_restarted(self):
        (self.dir / "bin" / "minerd").write_text(DIES.replace("time.sleep(0.4)", "time.sleep(300)"))
        app = self.app(CONFIG + "auto_restart = true\n")
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            pid = await self.start_mining(app, pilot)
            await pilot.press("m")
            self.assertTrue(await self.until(pilot, lambda: not app.miner.running))
            await pilot.pause(1.0)
            self.assertFalse(app.miner.running)
            self.assertFalse(app.restart_waiting)
            self.assertFalse(alive(pid))

    async def test_closing_while_a_restart_waits_starts_nothing(self):
        app = self.app(CONFIG + "auto_restart = true\n")
        app.restart_delay = 1.0
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            await pilot.press("m")
            self.assertTrue(await self.until(pilot, lambda: app.restart_waiting, 5))
            app.exit()
        self.assertFalse(app.miner.running)
        self.assertFalse(app.restart_waiting)


class Setups(Base):
    async def _pick(self, app, pilot, value):
        """Choose ``value`` in the open picker, as Enter on it would."""
        app.screen.dismiss(value)
        await pilot.pause(0.5)

    async def test_keep_then_switch_is_reviewed_and_backed_up(self):
        app = self.app()
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            await pilot.press("u")
            await pilot.pause(0.4)
            self.assertEqual(type(app.screen).__name__, "FilterPicker")
            await self._pick(app, pilot, app.KEEP)
            await self._pick(app, pilot, "Home")
            self.assertEqual(type(app.screen).__name__, "ReviewDialog")
            await pilot.press("k")
            await pilot.pause(0.5)
            self.assertIn("[setups.Home]", self.cfg.read_text())
            self.assertEqual(app.config.in_use(), "Home")
            self.assertEqual(len(backups.list_all(path=self.cfg)), 1)
            # change the settings, then switch back to Home with U
            app.config.set("threads", 1)
            app.config.save()
            self.assertEqual(app.config.in_use(), "")
            await pilot.press("u")
            await pilot.pause(0.4)
            await self._pick(app, pilot, "Home")
            self.assertEqual(type(app.screen).__name__, "ReviewDialog")
            self.assertIn("switching to Home", str(app.screen.query_one(".forge-panel-title").render()))
            await pilot.click("#save")
            await pilot.pause(0.5)
        self.assertIn("threads = 2", self.cfg.read_text().split("[setups")[0])
        self.assertEqual(Config.load(self.cfg).in_use(), "Home")
        self.assertEqual(len(backups.list_all(path=self.cfg)), 3)
        self.assertIn("# my notes", self.cfg.read_text())

    async def test_unsaved_changes_stop_a_switch(self):
        app = self.app(CONFIG + '\n[setups.Laptop]\npool = "stratum+tcp://eusolo.ckpool.org:3333"\n'
                                f'wallet = "{WALLET}"\nminer_name = "laptop"\nthreads = 1\nniceness = 19\n')
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            app.config.set("heat_limit", 80)
            await pilot.press("u")
            await pilot.pause(0.4)
            await self._pick(app, pilot, "Laptop")
            self.assertNotEqual(type(app.screen).__name__, "ReviewDialog")
            self.assertEqual(app.config.pending, {"heat_limit": 80})

    async def test_cancelling_the_switch_review_writes_nothing(self):
        text = CONFIG + ('\n[setups.Laptop]\npool = "stratum+tcp://eusolo.ckpool.org:3333"\n'
                         f'wallet = "{WALLET}"\nminer_name = "laptop"\nthreads = 1\nniceness = 19\n')
        app = self.app(text)
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause(0.5)
            await pilot.press("u")
            await pilot.pause(0.4)
            await self._pick(app, pilot, "Laptop")
            self.assertEqual(type(app.screen).__name__, "ReviewDialog")
            await pilot.press("escape")
            await pilot.pause(0.4)
        self.assertEqual(self.cfg.read_text(), text)
        self.assertEqual(backups.list_all(path=self.cfg), [])


if __name__ == "__main__":
    unittest.main()
