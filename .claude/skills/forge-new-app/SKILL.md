---
name: forge-new-app
description: Read BEFORE starting a new Forge app (a new section in forge-suite). The files a section starts with, every list that must learn its name, and the design-before-code order.
---

# A new Forge app is a new section

Never a new repository (Javier, 2026-10-05). One job per app. The name and the job are Javier's: ask if either is open.

**Before any code**
1. Issue on `jetomev/forge-suite`, branch `feat/<app>-<what>`.
2. `<app>/CLAUDE.md`: its one job, what stays with other apps, where it runs, how to run and test it (model: `windowforge/CLAUDE.md`).
3. `<app>/TODO.md`: a target line, `## Phase N · Name`, `- [ ]` items. `<app>/docs/DECISIONS.md`: D-1 with who decided and his words. `<app>/LICENSE`: the suite's.
4. The suite's `CLAUDE.md` Sections line and a block in the suite's `TODO.md`.
5. The design, drawn as terminal screens and approved by Javier **screen by screen**. Questions go in the chat, three at most, no question pages.

**With the first code** (copy the shape from `workspaceforge/`, the rules from `forgekit/`)
6. `main.py`, `<app>/<app>/__init__.py` with `__version__`, `app.py` on forgekit, the manual pages, `--hypeforge` for hypeForge Settings.
7. `<app>/tests/` (nothing writes to the real home folder), `<app>/docs/PACKAGING.md` and `tests/test_needs.py`. The app's line in `PROJECTS` in `scripts/needs-audit.py`.
8. Settings shared with another app are read from its **file**, never its code. Backup before every write.
9. Try it in the test VM before Javier's desktop.

**Once he approves it to publish**
10. `README.md`, a row in the suite's README saying **where it runs**, `testing/`, `<app>.desktop`, its page in hypeForge Settings.
11. `forge-release` for 1.0.0.

Check: `python3 scripts/check-versions.py` counts one app more once `__version__` exists.
