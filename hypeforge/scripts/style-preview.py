#!/usr/bin/env python3
"""See a whole style before it reaches the desktop (look program step 5).

Writes the chosen style + theme with hypeforge-theme into a throwaway config folder (every file:
Sway's look, the bar's layout and stylesheet, colours, notifications…), starts a screen-less Sway
with that look (one fake 2560×1440 screen), runs the Workspaces applet and the bar, opens a few
stand-in windows named like real apps, and photographs the screen. Nothing touches the real desktop.

    style-preview.py [--style rice] [--theme kognogos-mocha] [--out picture.png] [--scale 0.5] [--click X,Y [--rest S]] [--run CMD] [--notify]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
APPLETS = HERE / "applets"
NAMES = ("Daily", "Work", "Entertainment", "Gaming", "Monitoring", "Settings")


def ask(sock, kind, payload=""):
    with socket.socket(socket.AF_UNIX) as s:
        s.connect(sock)
        data = payload.encode()
        s.sendall(b"i3-ipc" + struct.pack("=II", len(data), kind) + data)
        head = s.recv(14, socket.MSG_WAITALL)
        size, _ = struct.unpack("=II", head[6:])
        return json.loads(s.recv(size, socket.MSG_WAITALL))


def panelkit_icons(theme: str) -> str:
    """The colour theme's icon set, the way the look tool names it."""
    sys.path.insert(0, str(HERE / "applets/panels"))
    import panelkit
    ht = panelkit.theme_tool()
    return ht.names_for(ht.themes()[theme], check=False)["icons"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--style", default="rice")
    ap.add_argument("--theme", default="kognogos-mocha")
    ap.add_argument("--out")
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--corners", default="style", help="straight, rounded or style (hypeforge-theme corners)")
    ap.add_argument("--click", help="X,Y: a left click there before the picture (e.g. a bar's menu title)")
    ap.add_argument("--notify", action="store_true", help="show two made-up notifications (mako, the style's own settings)")
    ap.add_argument("--run", help="a shell command run inside the hidden desktop before the picture (e.g. a launcher)")
    ap.add_argument("--rest", type=float, default=0.3, help="seconds the mouse rests on X,Y before the click (2 = its hover tip shows first)")
    ap.add_argument("--sway", default="sway", help="the Sway to run: ours shows the title bar buttons "
                    "(~/.local/opt/sway-hypeforge/current/bin/sway, or /opt/sway-hypeforge/bin/sway)")
    ap.add_argument("--fx", action="store_true", help="the SwayFX login instead (~/.local/opt/swayfx, on the graphics "
                    "card: SwayFX has no software drawing): the style's fx.conf, and the bar frosted (#83)")
    ap.add_argument("--buttons", action="store_true", help="floating windows' title bar buttons on, as on the desktop "
                    "(sway/config-buttons' three lines; needs --sway ours)")
    a = ap.parse_args()
    out = Path(a.out or HERE / f"logs/style-preview-{a.style}-{a.theme}{'' if a.corners == 'style' else '-' + a.corners}{'-fx' if a.fx else ''}.png")
    if a.fx:
        a.sway = str(Path("~/.local/opt/swayfx/bin/sway").expanduser())
    out.parent.mkdir(parents=True, exist_ok=True)
    base = Path(tempfile.mkdtemp(prefix="hfsty.", dir="/tmp"))
    run, conf = base / "r", base / "c"
    run.mkdir(mode=0o700)
    (conf / "hypeforge/applets").mkdir(parents=True)
    (conf / "hypeforge/applets/workspaces.toml").write_text(
        'enabled = true\nscreens = ["HEADLESS-1"]\n' + "".join(f'[[workspace]]\nname = "{n}"\n' for n in NAMES))
    real = Path.home() / ".config"
    for rel in ("hypeforge/applets/sections.toml", "hypeforge/applets/favourites.waybar.json",
                "hypeforge/bar/launcher.png"):   # read-only copies
        if (real / rel).exists():
            (conf / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(real / rel, conf / rel)
    # the pop-up lists' settings, pointed at THIS preview's look: the shared fuzzel.ini includes
    # "~/.config/…", the real home, so the lists wore the live look (F-81, 2026-10-20)
    lists = conf / "sway/fuzzel/fuzzel.ini"          # where the applets look (hfmenu.LOOK)
    lists.parent.mkdir(parents=True, exist_ok=True)
    lists.unlink(missing_ok=True)                     # never write through a link into the repo copy
    lists.write_text((HERE / "sway/fuzzel/fuzzel.ini").read_text().replace("include=~/.config/", f"include={conf}/"))
    sys.path.insert(0, str(APPLETS / "panels"))
    import panelkit
    ht = panelkit.theme_tool()
    ht.apply(a.style, a.theme, ht.Place(conf), reload=False, check_names=False, say=lambda *_: None, corners=a.corners)
    buttons = ("titlebar_buttons floating\ntitlebar_button minimize \U000f05b0 move scratchpad\n"
               "titlebar_button maximize \U000f05af fullscreen toggle\ntitlebar_button close \U000f05ad kill\n"
               if a.buttons else "")      # the symbols sway/config-buttons uses (2026-10-30, Rice piece 12)
    (base / "sway.conf").write_text(f"output HEADLESS-1 resolution 2560x1440\nxwayland disable\n"
                                    f"include {conf}/hypeforge/theme/sway.conf\n{buttons}"
                                    + (f"include {conf}/hypeforge/theme/fx.conf\n" if a.fx else ""))
    fakebin = base / "bin"
    fakebin.mkdir()
    (fakebin / "pgrep").write_text('#!/bin/sh\n[ "$1 $2" = "-x waybar" ] && exit 1\nexec /usr/bin/pgrep "$@"\n')
    (fakebin / "pgrep").chmod(0o755)
    env = {k: v for k, v in os.environ.items()
           if k not in ("SWAYSOCK", "WAYLAND_DISPLAY", "DISPLAY", "I3SOCK", "DBUS_SESSION_BUS_ADDRESS")}
    env.update(XDG_RUNTIME_DIR=str(run), XDG_CONFIG_HOME=str(conf), XDG_DATA_HOME=str(conf / ".local-data"), WLR_BACKENDS="headless",
               WLR_HEADLESS_OUTPUTS="1", WLR_LIBINPUT_NO_DEVICES="1", GDK_BACKEND="wayland",
               PATH=f"{fakebin}:{os.environ['PATH']}",
               XDG_CACHE_HOME=str(conf / ".cache"), XDG_STATE_HOME=str(conf / ".state"),
               HYPEFORGE_LIST_CARDS=os.environ.get("HYPEFORGE_LIST_CARDS", "1"))   # D-116's list cards (until they're on everywhere)
    # the clipboard: made-up copies in the preview's own history — never the person's (F-80, 2026-10-20)
    for sample in ("https://kognogos.org", "Meeting moved to 3 pm", "sudo nog update",
                   "The quick brown fox jumps over the lazy dog"):
        subprocess.run(["cliphist", "store"], input=sample.encode(), env=env)
    if not a.fx:
        env["WLR_RENDERER"] = "pixman"     # plain Sway draws in software here; SwayFX needs the graphics card
    bus = subprocess.run(["dbus-daemon", "--session", "--fork", "--print-address=1", "--print-pid=1"],
                         capture_output=True, text=True, env=env).stdout.split()
    env["DBUS_SESSION_BUS_ADDRESS"], bus_pid = bus[0], int(bus[1])
    # the look's icon set, as on the desktop: GTK on Wayland asks GSettings, and this bus's dconf writes into the
    # preview's own config folder, never the person's (2026-10-27: stock icons showed as blank pages)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.interface", "icon-theme",
                    panelkit_icons(a.theme)], env=env, capture_output=True)
    procs, log, sock = [], open(base / "preview.log", "w"), None
    try:
        procs.append(subprocess.Popen([a.sway] + (["--unsupported-gpu"] if a.fx else []) + ["-c", str(base / "sway.conf")],
                                      env=env, stdout=log, stderr=log))
        for _ in range(100):
            found = list(run.glob("sway-ipc.*.sock"))
            if found:
                sock = str(found[0]); break
            time.sleep(0.1)
        if not sock:
            print("the preview's Sway did not start; see", base / "preview.log"); return 1
        env["SWAYSOCK"] = sock
        env["WAYLAND_DISPLAY"] = next((p.name for p in run.glob("wayland-*") if not p.name.endswith(".lock")), "wayland-1")
        procs.append(subprocess.Popen([sys.executable, str(APPLETS / "workspaces/hypeforge-workspaces")], env=env, stdout=log, stderr=log))
        # the style's own applets (taskbar, menubar…) are started by Sway itself: the theme's
        # sway.conf has their exec_always lines — starting them again here raced them (10-10)
        started = {}
        time.sleep(1.5)
        window = ("import gi, sys; gi.require_version('Gtk','3.0'); from gi.repository import Gtk, GLib; "
                  "GLib.set_prgname(sys.argv[1]); w=Gtk.Window(); w.add(Gtk.Label(label=sys.argv[1])); w.show_all(); "
                  "GLib.timeout_add_seconds(90, Gtk.main_quit); Gtk.main()")
        for ws, names in ((3, ("spotify",)), (1, ("google-chrome", "thunar", "gimp"))):
            subprocess.run([sys.executable, str(APPLETS / "workspaces/hypeforge-workspaces"), "go", str(ws)], env=env)
            for n in names:
                procs.append(subprocess.Popen([sys.executable, "-c", window, n], env=env, stdout=log, stderr=log))
                time.sleep(0.8)
        # through hypeforge-bar, as at login: it fills in each click's {popup} place (2026-10-20: a raw
        # Waybar handed the pop-ups the bare token, so no panel opened on a --click of the right side)
        subprocess.run([sys.executable, str(APPLETS / "bar/hypeforge-bar"), "start"], env=env, stdout=log, stderr=log)
        time.sleep(4)
        for name in ht.styles()[a.style].get("layout", {}).get("applets", []):
            pid = next((f for f in run.glob(f"hypeforge-*{name}.pid")), None)
            print(f"applet {name}: " + ("running" if pid else "NOT running"), file=sys.stderr)
        if a.notify:                  # the style's mako settings, two made-up notifications (never the person's)
            procs.append(subprocess.Popen(["mako"], env=env, stdout=log, stderr=log))
            time.sleep(0.8)
            for app, icon, head, body, urgency in (
                    ("nog", "system-software-update", "12 updates ready", "Open nogForge to see them, or wait for tonight", "normal"),
                    ("Screenshot", "applets-screenshooter", "Screenshot saved", "Pictures/Screenshots · copied, ready to paste", "low")):
                subprocess.run(["notify-send", "-a", app, "-i", icon, "-u", urgency, "-t", "60000", head, body], env=env)
            time.sleep(1)
        if a.click:                   # a real click: the hidden Sway has no mouse, fake-pointer.py is one
            x, y = a.click.split(",")
            procs.append(subprocess.Popen([sys.executable, str(HERE / "scripts/fake-pointer.py"), x, y, "--click",
                                           "--hold", "10", "--rest", str(a.rest)], env=env, stdout=log, stderr=log))
            time.sleep(3 + a.rest)
        if a.run:                     # e.g. HYPEFORGE_LAUNCHER=start-panel …/hypeforge-sections key
            procs.append(subprocess.Popen(["sh", "-c", a.run], env=env, stdout=log, stderr=log))
            time.sleep(3)
        shot = base / "shot.png"
        subprocess.run(["grim", "-s", str(a.scale), str(shot)], env=env, check=True)
        out.write_bytes(shot.read_bytes())
        print(out)
        return 0
    finally:
        subprocess.run([sys.executable, str(APPLETS / "bar/hypeforge-bar"), "stop"], env=env, capture_output=True)
        try:
            ask(sock, 0, "exit") if sock else None
        except Exception:
            pass
        for p in reversed(procs):
            p.terminate()
        for p in procs:
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
        try:
            os.kill(bus_pid, 15)
        except (NameError, OSError):
            pass


if __name__ == "__main__":
    sys.exit(main())
