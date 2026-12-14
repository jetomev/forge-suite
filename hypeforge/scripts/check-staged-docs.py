#!/usr/bin/env python3
"""Warn (never block) when a hypeForge change skips the page that should move with it (room review H6, 2026-12-13).

Two rules from hypeforge/CLAUDE.md, both Javier's (2026-10-05):
  - The look is written down: colours, fonts, sizes, corners, shades or themes change → docs/THEME.md in the same commit.
  - Help moves with the desktop: a new or changed feature → its guide page in applets/help/guide/ (and pages.toml).

Looks only at the staged files. Prints a warning and always exits 0: a change can rightly skip them
(a bug fix that changes nothing a person sees), so the commit goes on — the warning makes the skip visible.
"""

import subprocess
import sys

staged = subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True).stdout.split()

LOOK = ("hypeforge/themes/", "hypeforge/styles/")
look = [f for f in staged if f.startswith(LOOK) or (f.startswith("hypeforge/") and f.endswith(".css"))]
if look and "hypeforge/docs/THEME.md" not in staged:
    print(f"warning: {len(look)} look file(s) staged ({look[0]}…) but not hypeforge/docs/THEME.md — the look is written down.")

applets = [f for f in staged if f.startswith("hypeforge/applets/") and not f.startswith("hypeforge/applets/help/")
           and not f.endswith(".css")]
if applets and not any(f.startswith("hypeforge/applets/help/guide/") or f == "hypeforge/applets/help/pages.toml"
                       for f in staged):
    print(f"warning: {len(applets)} applet file(s) staged ({applets[0]}…) but no guide page — help moves with the desktop.")

sys.exit(0)
