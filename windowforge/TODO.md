# windowForge — the list

**Target: the Windows page of hypeForge Settings, KognogOS v1.0 (April 2027); started 2026-12-08 (D-1).** Section of the Forge Suite (D-60). Issue #141. Updated after every step.

## Phase 0 · Design
- [x] What exists, read on the machine: the mode in `layout.toml` (`hfmode.py`), the floating numbers fixed in `hypeforge-layout` (16 px edge, 32 px step), Win + arrows always snap, tuck-away always on, Placement's `placement.toml` (his order of 10-07), editable by hand only
- [x] Design page: Mode, Floating, Tiling, Save; 10 questions — `docs/design/v0.1.0-screens.html`, published https://claude.ai/artifact/G6mbv46hTEFjZS5cB1vCuj
- [x] Javier's review, round 1 (D-3): 6 answered, 4 drawings commented
- [x] Round 2 (D-4): how a 2x2 screen fills; keep "Back to my saved order"
- [x] Redrawn: Floating (notes beside, no tuck-away), Tiling (2x2, free order), How a screen fills (new), Save (pictures)
- [ ] Round 3: his check of the redraw **(waiting on Javier)**
- [ ] Build follow-ups from D-3/D-4: `settings.py` order becomes (screen, quarter) pairs; hypeForge Placement learns quarters and the split rule; tuck-away off in floating mode

## Phase 1 · Build
- [ ] The settings: the mode and floating options (`layout.toml`, shared with hfmode), Placement's file (screens, the fill order as screens, D-2), backups
- [ ] hypeForge reads the floating options: the step, snapping on/off, tuck-away on/off; hfmode keeps them when the bar's button switches the mode
- [ ] The three pages and the save pop-up, on forgekit
- [ ] hypeForge Settings: the Windows page under Look; Help
- [ ] themeForge: the Windows drop-down leaves the Theme Picker (D-1)
- [ ] Tests seen failing first; pictures; the test computer; then Javier's desktop
- [ ] Javier's run → 1.0.0 → release → AUR after his install test
