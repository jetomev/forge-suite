#!/usr/bin/env python3
"""Which hidden benches a hypeForge change must pass before it goes live (room review H5, 2026-12-14).

The rules are hypeforge/CLAUDE.md's ("The hidden bench before going live", "The look's benches"); this
only looks them up from the changed files, so none is forgotten. It runs nothing.

    pick-benches.py                 everything changed since origin/main, plus what isn't committed yet
    pick-benches.py FILE…           these files (paths from the repository's top)

An applet no rule names is listed as "no bench of its own": say so in the report, never call it benched.
"""

import fnmatch
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TWO_MODES = ["headless-check.py --mode tiling", "headless-check.py --mode floating"]
LOOK = ["style-preview.py (look at the picture)", "switch-bench.py", "theme-bench.py",
        "look-switch-bench.py --my-pins --busy-title"]
REDRAW = ["look-switch-bench.py --my-pins --busy-title"]

# (files under hypeforge/, the benches they need); a file can match several lines and gets them all
RULES = [
    (["applets/workspaces/*", "applets/placement/*", "applets/layout/*", "applets/common/hfapps.py",
      "applets/common/hfplace.py", "applets/common/hfmode.py", "applets/common/hfsway.py"], TWO_MODES),
    (["applets/workspaces/*"], ["screens-off-bench.py"]),
    (["applets/theme/*", "themes/*", "styles/*", "*.css"], LOOK),
    (["applets/theme/hypeforge-theme"], ["gtk-live-bench.py", "bar-bench.py"]),
    (["applets/bar/*", "sway/waybar/*"], ["bar-bench.py", "bar-guard-bench.py"] + REDRAW),
    (["applets/common/hfbar.py"], ["sound-reload-bench.py", "bar-bench.py"] + REDRAW),
    (["applets/taskbar/*"], ["taskbar-bench.py"] + REDRAW),
    (["applets/menubar/*"], REDRAW),
    (["applets/tray/*", "applets/panels/views/traymenu.py"], ["tray-bench.py"]),
    (["applets/system/*", "applets/panels/views/system.py"], ["system-bench.py"]),
    (["applets/window/*", "applets/panels/views/windowmenu.py", "sway/config-buttons"],
     ["titlebar-bench.py", "titlebar-bench.py --ours"]),
    (["applets/tuck/*"], ["tuck-bench.py", "switcher-bench.py"]),
    (["applets/panels/views/switcher.py"], ["switcher-bench.py"]),
    (["applets/panels/hypeforge-panel", "applets/panels/panelkit.py"],
     ["bar-bench.py", "system-bench.py", "tray-bench.py"]),
    (["applets/panels/panelkit.py", "applets/panels/views/start.py", "applets/panels/views/quicksearch.py",
      "applets/common/hfapps.py", "applets/common/hfcache.py", "applets/common/hficons.py", "applets/common/hfmenu.py",
      "applets/common/hfpictures.py",
      "applets/common/hfscreen.py", "applets/sections/hypeforge-sections"], ["popup-bench.py", "popup-bench.py --stock"]),
    (["sway-hypeforge/*.patch", "sway-hypeforge/build.py", "sway-hypeforge/PKGBUILD"],
     ["titlebar-paint-bench.py", "winkey-bench.py", "titlebar-bench.py --ours"]),
    (["sway/config-fx", "sway/hypeforge-fx"], ["fx-bench.py"]),
    (["sway/config"], ["theme-bench.py", "winkey-bench.py"]),
]
# Never benched: help, settings lists a bench doesn't read, documents, tests, the benches themselves
SKIP = ["applets/help/*", "docs/*", "testing/*", "tests/*", "scripts/*", "assets/*", "*.md", "*.png", ".board", "LICENSE"]


def pick(files):
    """(benches in order, each with the files that ask for it; code files no rule names)."""
    need, alone = {}, []
    for f in files:
        if not f.startswith("hypeforge/"):
            continue
        name = f[len("hypeforge/"):]
        if any(fnmatch.fnmatch(name, p) for p in SKIP):
            continue
        hit = False
        for patterns, benches in RULES:
            if any(fnmatch.fnmatch(name, p) for p in patterns):
                hit = True
                for b in benches:
                    asked = need.setdefault(b, [])
                    if name not in asked:
                        asked.append(name)
        if not hit:
            alone.append(name)
    return need, alone


def git(*args):
    out = subprocess.run(["git", "-C", str(ROOT), "-c", "core.quotePath=false", *args], capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"pick-benches: git {' '.join(args)} failed: {out.stderr.strip()}")
    return [line for line in out.stdout.splitlines() if line]


def changed():
    files = git("diff", "--name-only", "origin/main...HEAD") + git("diff", "--name-only", "HEAD")
    return sorted(set(files + git("ls-files", "--others", "--exclude-standard")))


def main():
    files = sys.argv[1:] or changed()
    need, alone = pick(files)
    if not need:
        print("pick-benches: no bench asked for")
    for bench, why in need.items():
        more = f" +{len(why) - 3} more" if len(why) > 3 else ""
        print(f"  python3 hypeforge/scripts/{bench}\n      for {', '.join(why[:3])}{more}")
    if alone:
        print("no bench of its own (unit tests, then a careful look): " + ", ".join(alone))


if __name__ == "__main__":
    main()
