# hypeForge — project rules

*How this project is built, tested and shipped. Written for the AI co-developer, and public on purpose: it is part of how the human + AI method is documented.*

## What it is
The KognogOS desktop on **Sway** (D-45): tiling, terminal apps first. Each feature is a small applet (`applets/`, D-47); every setting becomes its own Forge Suite app, held by **hypeForge Settings**, the control centre (D-59). **There is no installer app yet.**

## Non-negotiables (from docs/DECISIONS.md)
- **The three-part rule (D-57):** terminal apps first (1), Sway-compatible (2), smallest install (3). Nothing that brings KDE, GNOME or Hyprland pieces back (D-56): **KognogOS ships with Sway only.**
- **Every configurable thing is its own Forge app** on forgekit, with the same look; apps that connect read each other's settings files, never each other's code (D-59).
- **Any number of screens.** This desktop has three; hypeForge must work for one to six or more. Never hard-code three.
- **Packages go through nog.** Raw pacman/AUR only when strictly needed, and say why.
- **System pieces are applied by the app**, with a backup and an undo. Nothing outside `$HOME` is edited by hand.
- **The look is written down** (Javier, 2026-10-05): every change to colours, fonts, sizes, corners, shades or themes updates `docs/THEME.md` in the same commit — it is the Theme manager's blueprint.
- **Help moves with the desktop** (Javier, 2026-10-05): every new or changed feature updates its guide page in `applets/help/guide/` (and `pages.toml`) in the same commit — the key chart is checked by a script, the guide is not.
- **The key chart is checked on every commit** (`scripts/check-keys.py`, the pre-commit hook): a key added in `sway/config` must be in `applets/help/keys.toml`.
- **Must be readable on a plain text screen** (`TERM=linux`).
- **The hidden bench before going live** (F-51, 2026-10-09): any change to the Workspaces or Placement applets, or to `common/hfapps.py` / `hfplace.py`, passes `python3 scripts/headless-check.py` (a screen-less Sway with three fake screens; ~45 s) **before** it is switched on on the desktop. Unit tests with a fake Sway missed a loop that took the desktop down; the bench caught it on its first run.
- **The look's benches before Javier switches** (F-57, F-58, 2026-10-10): a new or changed style passes `scripts/style-preview.py` (the whole style on a hidden screen), `scripts/switch-bench.py` (every style switched **under a running bar** — the bar must survive) and `scripts/theme-bench.py`; an applet a style starts passes its own bench (`scripts/taskbar-bench.py`); a click on the bar can be tried hidden with `scripts/style-preview.py --click X,Y` (a real click: `scripts/fake-pointer.py`, the hidden Sway has no mouse); a change to how the bar starts or stops passes `scripts/bar-bench.py` (one bar per screen, pop-ups on the clicked screen, the real bar untouched) and `scripts/bar-guard-bench.py` (the bar guard, D-115: a crash comes back, a stop or a style switch doesn't count); a change to our Sway build's patches passes `scripts/titlebar-paint-bench.py` (F-87: the title bar painted edge to edge) and `scripts/winkey-bench.py` (D-123: Win alone opens the launcher, Win + anything else never does); a change to where pop-ups open, or to the app list and icons they read, passes `scripts/popup-bench.py` with and without `--stock` (#145: on the mouse's screen by a key, on the bar's by a click; timed); a change to how the bar reloads, or to `common/hfbar.py`, passes `scripts/sound-reload-bench.py` (F-86: a private sound service starting slowly; the bar must die without the wait and live with it). Fresh-start benches missed both bar losses of 10-10. **A switch done the real way** (F-89, 2026-11-04): a change to the look's switch, to how an applet redraws the bar, or to the Taskbar or Menu bar passes `scripts/look-switch-bench.py --my-pins --busy-title` (the bar started by its own tool, the style's applets by Sway's reload, a window retitled 20 times a second; every bar must be drawn within 8 s; its bar runs under its own name, so the desktop's own redraws never reach it).
- **We learn from every project we use, and we never compare** . No "better than" or "unlike X" framing anywhere. Credit anything adapted and keep its notice.

## Documentation, at every step
- A new decision goes in `docs/DECISIONS.md`: newest first, numbered D-n, dated, with who decided.
- `TODO.md` is updated after every step, and `bash scripts/status.sh` must still parse it (`## Phase N · Name`, `- [ ]` / `- [x]`).
- Research goes in `docs/research/YYYY-MM-DD-<topic>.md`, with the commands run and the sources read.
- The README stays accurate top to bottom at every commit. Roadmap and changelog are newest first. The README keeps only upcoming work and the two most recent releases.

## Release discipline
- Every phase ships as three steps: a `Phase N: <scope>` commit, then `docs: README + version bump for vX.Y.Z (Phase N complete)`, then an annotated, signed tag (`git tag -s -m`).
- Every commit carries a co-author trailer.
- Test matrices go in `testing/`, named `YYYYMMDD - Test Matrix for hypeForge vX-Y-Z.md`.
- Findings are numbered F-n and each gets an issue.
- The GitHub Release goes out before the AUR package.

## Assets
`assets/kognogos-emblem.png` (the bar's launcher button, the README), `assets/lock/` (the lock screen's blurred wallpaper). The new banner and social preview come with the public update, designed and approved first.

## Rules with their words (moved from memory, 2026-11-09)
- **Colour is never monotone** (Javier, 2026-10-10): "We can use white, black, and grays inside our color themes. If not, they are extremely monotone." · "Inside the window's colors are to much of the same. Thgat is where more contrast is needed to be use."
- **Live code changes in a side copy** (Claude's lesson, 2026-10-25, not his words): the panels run straight from this folder, so edit, bench and test in a git worktree, then fast-forward into main.
- **The tray is never restarted live** (Claude's lesson, proven 2026-10-17, not his words): a restart drops Claude Desktop's tray icon until Claude restarts; tray changes take effect at his next login.
