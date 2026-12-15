#!/usr/bin/env python3
"""The hidden bench for where pop-ups open and how fast (#145, 2026-12-15). Three fake screens on their own
Sway and message bus; the keyboard's focus stays on screen 1 while a fake mouse moves about:

  - by a key (no HYPEFORGE_OUTPUT), Quick Search, Kickoff, the App Library, the launcher's list and Favorites
    open on the mouse's screen and nowhere else
  - from a bar (HYPEFORGE_OUTPUT set), they open on that bar's screen, wherever the mouse is
  - each is timed from its start to its first picture, with nothing remembered and then remembered
  - each looks the same either way
  - the real desktop's bar is untouched

    popup-bench.py [--stock] [--applets DIR] [--runs N]

--stock: the packaged Sway, which doesn't say where the mouse is: a key opens on the focused screen.
--applets DIR: another copy's applets (the timings before a change).
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OURS = Path.home() / ".local/opt/sway-hypeforge/current/bin/sway"
W, H = 1280, 720


def main() -> int:
    args = sys.argv[1:]
    stock = "--stock" in args
    applets = Path(args[args.index("--applets") + 1]).resolve() if "--applets" in args else HERE / "applets"
    runs = int(args[args.index("--runs") + 1]) if "--runs" in args else 5
    if not stock and not OURS.exists():
        print("popup-bench: our Sway build isn't here; try --stock")
        return 1
    panel, sections = str(applets / "panels/hypeforge-panel"), str(applets / "sections/hypeforge-sections")
    popups = {"Quick Search": [panel, "search"],
              "Kickoff": [panel, "kickoff", "--edges", "bottom,left", "--margin", "bottom=60,left=8"],
              "App Library": [panel, "library", "--edges", "top", "--margin", "top=44"],
              "launcher list": [sections],
              "Favorites": [sections, "favorites"]}
    bars = lambda: subprocess.run(["pgrep", "-x", "waybar"], capture_output=True, text=True).stdout.split()
    real_bars = bars()
    base = Path(tempfile.mkdtemp(prefix="hfpop.", dir="/tmp"))
    run, conf, cache = base / "r", base / "c", base / "cache"
    run.mkdir(mode=0o700)
    real = Path.home() / ".config/hypeforge"
    for rel in ("applets/sections.toml", "theme/state.toml"):
        if (real / rel).exists():
            (conf / "hypeforge" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(real / rel, conf / "hypeforge" / rel)
    # the mouse must not take the focus along: that is exactly the case this is about
    (base / "sway.conf").write_text(f"output * resolution {W}x{H} bg #ff00ff solid_color\nxwayland disable\n"
                                    "focus_follows_mouse no\nmouse_warping none\n")
    env = {k: v for k, v in os.environ.items()
           if k not in ("SWAYSOCK", "WAYLAND_DISPLAY", "DISPLAY", "DBUS_SESSION_BUS_ADDRESS", "HYPEFORGE_OUTPUT")}
    env.update(XDG_RUNTIME_DIR=str(run), XDG_CONFIG_HOME=str(conf), XDG_CACHE_HOME=str(cache), GDK_BACKEND="wayland",
               WLR_BACKENDS="headless", WLR_RENDERER="pixman", WLR_HEADLESS_OUTPUTS="3", WLR_LIBINPUT_NO_DEVICES="1")
    bus = subprocess.run(["dbus-daemon", "--session", "--fork", "--print-address=1", "--print-pid=1"],
                         capture_output=True, text=True, env=env).stdout.split()
    env["DBUS_SESSION_BUS_ADDRESS"] = bus[0]
    log = open(base / "bench.log", "w")
    results = []

    def check(ok, what):
        results.append(bool(ok))
        print(("  ok    " if ok else "  FAIL  ") + what, flush=True)

    sway = subprocess.Popen(["/usr/bin/sway" if stock else str(OURS), "-c", str(base / "sway.conf")], env=env, stdout=log, stderr=log)
    mouse = None
    try:
        time.sleep(2)
        env["WAYLAND_DISPLAY"] = next(p.name for p in run.glob("wayland-*") if not p.name.endswith(".lock"))
        env["SWAYSOCK"] = next(str(p) for p in run.glob("sway-ipc.*.sock"))

        def ask(what):
            return json.loads(subprocess.run(["swaymsg", "-t", what, "-r"], env=env, capture_output=True, text=True).stdout)

        outs = sorted(ask("get_outputs"), key=lambda o: o["rect"]["x"])
        subprocess.run(["swaymsg", "focus", "output", outs[0]["name"]], env=env, capture_output=True)

        def shot(o):
            return subprocess.run(["grim", "-t", "ppm", "-o", o["name"], "-"], env=env, capture_output=True).stdout

        looks = [b""]                                    # the last pop-up's screen, as it was drawn

        def put_mouse(i):
            nonlocal mouse
            if mouse:
                mouse.terminate(); mouse.wait()
            r = outs[i]["rect"]
            mouse = subprocess.Popen([sys.executable, str(HERE / "scripts/fake-pointer.py"), str(r["x"] + W // 2), str(r["y"] + H - 5),
                                      "--width", str(W * 3), "--height", str(H), "--hold", "600"], env=env, stdout=log, stderr=log)
            time.sleep(1)

        def open_it(command, expect, output=None):
            """(seconds to the first picture on the expected screen or None, the screens it shows on)."""
            blank = [shot(o) for o in outs]
            mine = dict(env, **({"HYPEFORGE_OUTPUT": output} if output else {}))
            start = time.monotonic()
            p = subprocess.Popen([sys.executable, *command], env=mine, stdout=log, stderr=log)
            took = None
            while time.monotonic() - start < 6:
                if shot(outs[expect]) != blank[expect]:
                    took = time.monotonic() - start
                    break
            time.sleep(0.4)
            seen = [shot(o) for o in outs]
            looks[0] = seen[expect]
            on = [i + 1 for i, picture in enumerate(seen) if picture != blank[i]]
            # closed the way a second press does it
            subprocess.run([sys.executable, *command], env=mine, stdout=log, stderr=log, timeout=10)
            p.wait(10)
            time.sleep(0.3)
            return took, on

        for where in (2, 1):
            put_mouse(where)
            focused = next(i for i, o in enumerate(outs) if o["name"] == next(x["name"] for x in ask("get_outputs") if x["focused"]))
            check(focused == 0, f"the mouse on screen {where + 1}, the focus still on screen {focused + 1}")
            expect = 0 if stock else where
            for name, command in popups.items():
                _, on = open_it(command, expect)
                check(on == [expect + 1], f"{name} by a key opens on screen {expect + 1} only: {on}")
        for name, command in popups.items():
            _, on = open_it(command, 2, outs[2]["name"])
            check(on == [3], f"{name} from screen 3's bar opens there, the mouse on screen 2: {on}")
        here = 0 if stock or "--applets" in args else 1
        print(f"\n  start to first picture, {runs} runs each (middle value)")
        for name, command in popups.items():
            fresh, kept, apart = [], [], []
            for _ in range(runs):
                shutil.rmtree(cache / "hypeforge", ignore_errors=True)
                fresh.append(open_it(command, here)[0])
                as_fresh = looks[0]
                kept.append(open_it(command, here)[0])
                apart.append(sum(a != b for a, b in zip(as_fresh, looks[0])))
            if None in fresh + kept:
                print(f"  {name:14} never seen on screen {here + 1}")
                continue
            print(f"  {name:14} nothing remembered {statistics.median(fresh) * 1000:4.0f} ms · remembered {statistics.median(kept) * 1000:4.0f} ms")
            # a blinking text cursor is a few hundred bytes; one wrong icon is thousands
            check(max(apart) < 600, f"{name} looks the same drawn fresh and remembered (bytes apart: {apart})")
    finally:
        if mouse:
            mouse.terminate()
        sway.terminate()
        os.kill(int(bus[1]), signal.SIGTERM)
    check(bars() == real_bars, f"the real desktop's bar untouched ({' '.join(real_bars) or 'none'})")
    print(f"\nRESULT: {sum(results)}/{len(results)} passed" + ("" if all(results) else f"; see {base / 'bench.log'}"))
    if all(results):
        shutil.rmtree(base, ignore_errors=True)
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
