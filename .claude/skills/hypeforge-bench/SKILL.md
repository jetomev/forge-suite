---
name: hypeforge-bench
description: Read BEFORE a hypeForge change goes live on the desktop (applets, the bar, the look, sway/config, our Sway's patches). Picks the hidden benches the changed files must pass, runs them, and says what stays unproven.
---

# Which benches, then run them

The rules are in `hypeforge/CLAUDE.md`. `hypeforge/scripts/pick-benches.py` looks them up from the changed files.

1. `git fetch -q origin`, then `python3 hypeforge/scripts/pick-benches.py` (everything since origin/main), or give it the files.
2. Work in a **side copy** (a git worktree): the desktop's pop-ups and watchers run straight from this folder.
3. Unit tests first: `python3 -m unittest discover -s hypeforge/tests` (about 2.5 minutes, in the background). Report the count.
4. Run the named benches **one at a time**, the long ones in the background. Read each bench's docstring first: some need our own Sway build, Chrome or the graphics card.
5. After each one, check the real desktop's bar is still the same process: `pgrep -x waybar` before and after. A bench killed it six times on 2026-12-08.
6. Report bench by bench: passed, failed or not run, with the numbers. `switch-bench.py` exits 1 even when every check passes (#139): read its lines, not its exit code, until that is fixed.
7. "No bench of its own" is an honest result. Say it; never call that piece benched.
8. Going live is a separate step with Javier's yes. **Never restart the tray live**: tray changes wait for his next login. Window-behaviour changes go through the test VM first.

A new bench or applet → a line in `RULES` in the script. `tests/test_pick_benches.py` fails while a `*-bench.py` is named by no rule.
