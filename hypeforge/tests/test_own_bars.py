"""The look switcher touches only its own session's bars (2026-12-08: a bench switching looks on a
hidden screen ran `pkill -x waybar` and took Javier's real bar down six times)."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("hf_theme_ob", str(REPO / "applets/theme/hypeforge-theme"))
spec = importlib.util.spec_from_loader("hf_theme_ob", loader)
ht = importlib.util.module_from_spec(spec)
loader.exec_module(ht)


def fake(root: Path, pid: int, comm: str, runtime: str):
    d = root / str(pid)
    d.mkdir()
    (d / "comm").write_text(comm + "\n")
    (d / "environ").write_bytes(b"HOME=/home/x\0XDG_RUNTIME_DIR=" + runtime.encode() + b"\0")


class OwnBars(unittest.TestCase):
    def test_only_the_bars_of_this_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake(root, 100, "waybar", "/run/user/1000")            # the real desktop's bar
            fake(root, 200, "waybar", "/tmp/bench/run")            # a hidden screen's bar
            fake(root, 300, "swaybg", "/tmp/bench/run")
            (root / "self").mkdir()
            self.assertEqual(ht.own_waybars(root, "/tmp/bench/run"), [200])
            self.assertEqual(ht.own_waybars(root, "/run/user/1000"), [100])

    def test_no_bar_is_signalled_by_name_alone(self):
        text = (REPO / "applets/theme/hypeforge-theme").read_text()
        self.assertIsNone(re.search(r"p(kill|grep)\"?,[^\n]*waybar", text), "pkill/pgrep waybar hits every bar on the computer")
