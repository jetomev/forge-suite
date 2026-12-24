# windowForge — the list

**Target: the Windows page of hypeForge Settings, KognogOS v1.0 (April 2027); started 2026-12-08 (D-1).** Section of the Forge Suite (D-60). Issue #141. Updated after every step.

## Phase 0 · Design
- [x] What exists, read on the machine: the mode in `layout.toml` (`hfmode.py`), the floating numbers fixed in `hypeforge-layout` (16 px edge, 32 px step), Win + arrows always snap, tuck-away always on, Placement's `placement.toml` (his order of 10-07), editable by hand only
- [x] Design page: Mode, Floating, Tiling, Save; 10 questions — `docs/design/v0.1.0-screens.html`, published https://claude.ai/artifact/G6mbv46hTEFjZS5cB1vCuj
- [x] Javier's review, round 1 (D-3): 6 answered, 4 drawings commented
- [x] Round 2 (D-4): how a 2x2 screen fills; keep "Back to my saved order"
- [x] Redrawn: Floating (notes beside, no tuck-away), Tiling (2x2, free order), How a screen fills (new), Save (pictures)
- [x] Round 3: approved, "yes! they look good! let's go!" (D-5); the page taken down

## Phase 1 · Build
- [x] The settings: the mode and floating options (`layout.toml`, shared with hfmode), Placement's file (screens, each window's screen + quarter, D-3/D-4; old names still read), backups
- [x] hypeForge reads the floating options: the step, snapping on/off; hfmode keeps them when the bar's button switches the mode
- [x] hypeForge Placement: every screen 2x2, his split rule (D-4), tabs round the leftover quarter; `tests/test_quarters.py` (13, seen failing first)
- [x] Tuck-away: never in floating mode, no longer an option (D-3)
- [x] Asked Javier 2026-12-08: the manual tuck-away in floating mode → **no** (D-6); and new: double click on the title bar = maximize, again = back (hypeForge D-131, our Sway's patch 7; bench 33/33 on a hidden screen)
- [x] Asked Javier: the title bar's "_" button and a program's own minimize button (patch 6) in floating mode — **"Keep them tucking"** (2026-12-08, D-7)
- [x] His try of the double click on our own title bar: **"Works"** (2026-12-08, #142)
- [x] #144 double bars fixed (hypeForge `1e4d0cc`); test VM **17/17** 2026-12-08 21:3x (`d86fb8c`); live on his desktop · **merged into main 2026-12-08 (`de4a71c`)**, #144 closed
- [x] His try on this desktop: the patched Sway installed 2026-12-08 (old kept as `1.12.before-d131`); after his relogin, the double click and middle click switched on live from this copy; **"Works"** 2026-12-08
- [x] The three pages and the save pop-up, on forgekit (2026-12-08): Mode and Floating act at once (hypeForge's own switch; the file, read fresh by hypeForge); Tiling: Your screens (s), the order list (↑↓ ←→ Space + - a d r) beside the screens drawn, problems shown; Save = Before/Now pictures; then Placement reloads. Manual (4 pages), `main.py --hypeforge`
- [x] Tests: `tests/test_app.py` (11 Pilot tests, nothing written for real) + settings = 21, all pass; pictures in `docs/screenshots/` (the Save pop-up's first draw wrapped and hid its buttons: widened, seen fixed)
- [x] hypeForge Settings: the Windows page under Look, its Home card; Help (2026-12-16, D-8). On Javier's desktop it also needs the new page in his own `~/.config/hypeforge/applets/settings.toml`
- [x] The open page follows the bar's button, and never writes an old mode back (D-8); tests 23
- [x] themeForge: the Windows drop-down leaves the Theme Picker (D-1; themeForge D-15, 2026-12-16)
- [x] The test computer (VM `kognog-hypeforge`), live, 2026-12-08: **14/14** (`scripts/vm-run.sh` + `vm-live-checks.py`; snapshot `before-windowforge`): Your screens from Sway; Mode both ways through hypeForge's switch; step + snap written and read at once; an order saved and real windows following it (Placement reloaded); double click maximizes / restores; middle click tucks nothing; the look bench 33/33 with the real bar untouched (#143). First run 14/15: my reload check looked for a log line the reload never writes, and the saved order matched the old one, so it proved nothing; fixed to a different order
- [x] The Tiling page made simple (D-9, 2026-12-24): pick a screen, click where the next window goes; the Mode page's choice no longer cut off in a narrow pane; tests 28
- [x] Javier used the new Tiling page on his desktop and saved his order with it (2026-12-24 16:08, read from the saved file); then on the Home Desk (hype-02): **"Yes, release it"** (16:17)
- [x] New pictures (`scripts/make-screenshots.py`, drawn by Chrome: rsvg-convert bent the boxes); the VM's live checks on the new page: **18/18** (2026-12-24 16:22)
- [x] README, CHANGELOG, ROADMAP, PACKAGING, the suite's README row; 1.0.0; tests 29 (3 skip outside the repository)
- [ ] GitHub release `windowforge-v1.0.0`
- [ ] The AUR recipe built (`~/Programs/aur-windowforge/`), then Javier's install test
- [ ] AUR push, only on his pass
- [ ] Javier's desktop: new windows open in the spots he saved (matrix row 8)
- [ ] A real text console (matrix row 10)
