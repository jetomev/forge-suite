#!/usr/bin/env python3
"""windowForge's live checks, run INSIDE the test VM (kognog-hypeforge) as javier, in its hypeForge Sway
session. Never on Javier's desktop: it switches the window mode, writes the settings and opens windows.

  1. the app, driven by Textual's Pilot with live=True: Mode switches through hypeForge's own switch,
     Floating writes the step and snap, Tiling saves an order and Window Placement reloads
  2. real windows in tiling mode land where Javier's rule (D-4) says
  3. floating mode: a double click on our title bar maximizes, again puts it back (D-131, patch 7);
     a middle click tucks nothing away (D-6)
  4. #143: the look-switching bench on a hidden screen leaves this session's real bar running

Prints PASS/FAIL lines and "RESULT: n/m".
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import time
import tomllib
from pathlib import Path

HOME = Path.home()
REPO = HOME / "Programs/forge-suite"
HF = REPO / "hypeforge"
sys.path[:0] = [str(REPO / "windowforge"), str(REPO / "forgekit")]
APPLETS = HOME / ".config/hypeforge/applets"
results: list[bool] = []


def check(ok: bool, what: str) -> None:
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + what, flush=True)


def sway(*cmd: str):
    return json.loads(subprocess.run(["swaymsg", "-r", *cmd], capture_output=True, text=True).stdout or "null")


def wins() -> dict:
    out = {}

    def walk(n, scratch=False):
        if n.get("pid") and n.get("app_id"):
            out[n["app_id"]] = {**n, "scratch": scratch}
        for k in n.get("nodes", []) + n.get("floating_nodes", []):
            walk(k, scratch or n.get("name") == "__i3_scratch")
    walk(sway("-t", "get_tree"))
    return out


def mode_file() -> dict:
    try:
        return tomllib.loads((APPLETS / "layout.toml").read_text())
    except OSError:
        return {}


def open_foot(app_id: str) -> None:
    import shutil
    cmd = (["foot", "--app-id", app_id] if shutil.which("foot") else ["alacritty", "--class", app_id, "-e"])
    subprocess.Popen(cmd + ["sh", "-c", "sleep 600"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        if app_id in wins():
            break
        time.sleep(0.25)
    time.sleep(1.0)


def close(app_id: str) -> None:
    sway(f'[app_id="{app_id}"] kill')
    time.sleep(0.6)


# ---- 1 · the app, live ---------------------------------------------------------------------------------
async def the_app() -> None:
    from windowforge.app import WindowForgeApp
    from windowforge.settings import Placement

    app = WindowForgeApp()
    async with app.run_test(size=(140, 44)) as pilot:
        await pilot.pause(0.5)
        check(app.session.pending.screens == [o["name"] for o in sway("-t", "get_outputs")],
              f"Your screens filled from Sway ({app.session.pending.screens})")

        app.set_mode("tiling")
        await pilot.pause(1.5)
        status = subprocess.run([str(HF / "applets/layout/hypeforge-layout"), "status"], capture_output=True, text=True).stdout.strip()
        check(mode_file().get("mode") == "tiling" and "tiling" in status, f"Mode → tiling, through hypeForge's switch ({status})")
        app.set_mode("floating")
        await pilot.pause(1.5)
        status = subprocess.run([str(HF / "applets/layout/hypeforge-layout"), "status"], capture_output=True, text=True).stdout.strip()
        check(mode_file().get("mode") == "floating" and "floating" in status, f"Mode → floating ({status})")

        app.set_floating(step=48, snap=False)
        await pilot.pause(0.3)
        f = mode_file()
        check(f.get("step") == 48 and f.get("snap") is False and f.get("mode") == "floating",
              f"Floating: step 48 and snap off written, the mode kept ({f})")
        sys.path.insert(0, str(HF / "applets/common"))
        import hfmode
        check(hfmode.options() == {"step": 48, "snap": False} or (hfmode.options()["step"], hfmode.options()["snap"]) == (48, False),
              "hypeForge reads them at once (hfmode.options)")
        app.set_floating(step=32, snap=True)
        await pilot.pause(0.3)

        # the page itself (D-9), its buttons clicked. An order unlike the VM's old one (whole · top-right ·
        # bottom-right), so the windows in step 2 can only land this way if Placement really read the saved
        # file (its reload restarts it in place, no log)
        want = [(1, "whole"), (1, "bottom-right"), (1, "top-right")]

        async def click(words: str) -> None:
            for b in app.query("Button"):
                if b.display and (b.id or "").startswith("wf-spot-") and words in str(b.label):
                    await pilot.click(f"#{b.id}")
                    await pilot.pause(0.3)
                    return
            raise RuntimeError(f"no button says {words!r}")

        await pilot.press("escape", "3")
        await pilot.pause(0.5)
        await pilot.click("#wf-over")
        await pilot.pause(0.3)
        for words in ("Whole screen", "Below", "Top right"):
            await click(words)
        check(app.session.pending.order == want, f"Tiling page: Whole screen, Below, Top right clicked ({app.session.pending.order})")
        await pilot.click("#wf-save-here")
        await pilot.pause(0.8)
        await pilot.press("enter")                 # the Save pop-up: Before / Now, then Save
        await pilot.pause(2.0)
        saved = Placement.load()
        check(saved.order == want, f"Tiling: the order saved ({saved.order})")
        check(app.session.change_count == 0, "nothing left unsaved")


# ---- 2 · real windows, tiling ----------------------------------------------------------------------------
def tiling_windows() -> None:
    subprocess.run([str(HF / "applets/layout/hypeforge-layout"), "tile"], capture_output=True)
    time.sleep(1.0)
    sway("workspace", "number", "7")
    time.sleep(0.5)
    for a in ("wf-one", "wf-two", "wf-three"):
        open_foot(a)
    time.sleep(1.5)
    w = wins()
    r = {a: w[a]["rect"] for a in ("wf-one", "wf-two", "wf-three") if a in w}
    out = sway("-t", "get_workspaces")
    print("    rects:", {a: (v["x"], v["y"], v["width"], v["height"]) for a, v in r.items()}, flush=True)
    ok = len(r) == 3
    if ok:
        one, two, three = r["wf-one"], r["wf-two"], r["wf-three"]
        ok = (two["y"] > one["y"] and two["width"] > one["width"] * 1.6    # two along the bottom, full width
              and abs(one["y"] - three["y"]) < 4 and three["x"] > one["x"]  # one top-left, three top-right
              and abs(one["width"] - three["width"]) < 4)
    check(ok, "tiling, the order just saved (Placement reloaded): 1 whole → 2 below pushes 1 up → "
              "3 top-right splits the top (D-4)")
    for a in ("wf-one", "wf-two", "wf-three"):
        close(a)
    subprocess.run([str(HF / "applets/layout/hypeforge-layout"), "float"], capture_output=True)
    time.sleep(1.0)


# ---- 3 · floating: double click, middle click -----------------------------------------------------------
def floating_clicks() -> None:
    out = [o for o in sway("-t", "get_outputs") if o.get("active")][0]["rect"]
    pointer = HF / "scripts/fake-pointer.py"

    def mouse(*args):
        subprocess.run([sys.executable, str(pointer), *map(str, args), "--width", str(out["width"]),
                        "--height", str(out["height"]), "--hold", "0.3"], capture_output=True, timeout=20)
        time.sleep(0.8)

    open_foot("wf-float")
    w = wins()["wf-float"]
    check(w["type"] == "floating_con" and w["border"] == "normal", f"a new window floats with our title bar ({w['type']}, {w['border']})")
    before = w["rect"]
    x, y = before["x"] + 80, before["y"] - w["deco_rect"]["height"] // 2
    mouse(x, y, "--click", "--double")
    big = wins()["wf-float"]["rect"]
    check(big["width"] >= out["width"] - 40 and big["height"] >= out["height"] - 120,
          f"double click on the title bar maximizes ({big['width']}×{big['height']} of {out['width']}×{out['height']})")
    n = wins()["wf-float"]
    mouse(n["rect"]["x"] + 80, n["rect"]["y"] - n["deco_rect"]["height"] // 2, "--click", "--double")
    back = wins()["wf-float"]["rect"]
    check((back["x"], back["y"], back["width"], back["height"]) == (before["x"], before["y"], before["width"], before["height"]),
          f"double click again puts it back ({back['x']},{back['y']} {back['width']}×{back['height']})")
    n = wins()["wf-float"]
    mouse(n["rect"]["x"] + 80, n["rect"]["y"] - n["deco_rect"]["height"] // 2, "--click", "--button", "middle")
    check(not wins()["wf-float"]["scratch"], "floating mode: a middle click tucks nothing away (D-6)")
    close("wf-float")


# ---- 3b · #144: programs that draw their own bar never get ours on top ---------------------------------
def own_bar_programs() -> None:
    def settle(app_id: str, want: str, secs: float = 8.0) -> str:
        end = time.time() + secs
        while time.time() < end:
            b = wins().get(app_id, {}).get("border")
            if b == want:
                return b
            time.sleep(0.5)
        return wins().get(app_id, {}).get("border", "?")

    open_foot("google-chrome")                 # a stand-in with Chrome's window name
    got = settle("google-chrome", "csd")
    check(got == "csd", f"#144: a floating window named like Chrome is left its own bar ({got})")
    sway('[app_id="google-chrome"] border normal')      # what Sway did after Javier's login
    got = settle("google-chrome", "csd")
    check(got == "csd", f"#144: Sway calling it \"normal\" again is undone by the watcher ({got})")
    close("google-chrome")
    open_foot("wf-other")
    sway('[app_id="wf-other"] border pixel 2')
    got = settle("wf-other", "normal")
    check(got == "normal", f"#144: any other floating window still gets our title bar ({got})")
    close("wf-other")


# ---- 4 · #143: the bench leaves the real bar alone -----------------------------------------------------
def bench_spares_the_bar() -> None:
    bars = subprocess.run(["pgrep", "-x", "waybar"], capture_output=True, text=True).stdout.split()
    env = {**os.environ, "HYPEFORGE_SWAY_BIN": "/opt/sway-hypeforge/bin/sway"}
    r = subprocess.run([sys.executable, str(HF / "scripts/titlebar-bench.py"), "--ours"], capture_output=True, text=True,
                       env=env, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.startswith("RESULT")]
    print("    bench:", tail[-1] if tail else r.stdout[-300:], flush=True)
    still = subprocess.run(["pgrep", "-x", "waybar"], capture_output=True, text=True).stdout.split()
    check(bool(bars) and set(bars) <= set(still), f"#143: this session's bar survived the look-switching bench ({bars} → {still})")
    check(bool(tail) and "passed" in tail[-1] and tail[-1].split()[1].split("/")[0] == tail[-1].split()[1].split("/")[1].rstrip(";"),
          "the bench itself passed with our Sway")


if __name__ == "__main__":
    os.environ.setdefault("SWAYSOCK", next(iter(sorted(Path(os.environ["XDG_RUNTIME_DIR"]).glob("sway-ipc.*.sock"))), ""))
    os.environ.setdefault("WAYLAND_DISPLAY", "wayland-1")
    for step in (lambda: asyncio.run(the_app()), tiling_windows, floating_clicks, own_bar_programs, bench_spares_the_bar):
        try:
            step()
        except Exception as e:      # a step that falls over is a FAIL, the next still runs
            check(False, f"{getattr(step, '__name__', 'the app')} stopped: {type(e).__name__}: {e}")
    print(f"\nRESULT: {sum(results)}/{len(results)} passed", flush=True)
    sys.exit(0 if all(results) else 1)
