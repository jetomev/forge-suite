# themeForge — the list

**Target: the Look page of hypeForge Settings, KognogOS v1.0 (April 2027); started 2026-10-11 (D-1).** Section of the Forge Suite (D-60). Issue #84. Updated after every step.

## 2026-10-11 · What it needs, measured
- [x] **What it needs** checked again by the suite audit (2026-10-11, #91): the list from this morning holds

## Phase 1 · Theme Picker (0.1.0)
- [x] Reading hypeForge's look: the seven styles (with a `summary` each, in hypeForge's `style.toml`), the 25 colour themes with a colour strip, the look in use (`state.toml`); apply and undo through `hypeforge-theme`
- [x] One page: Theme and Color drop-downs, what's in use now, the changes bar (Apply (F10) · Put Back), Undo Last Apply (u); the manual (1 page); `--hypeforge`
- [x] hypeForge: the **Look** page + Home card in Settings, a launcher entry (Settings group), the Forge float rule — repo + live
- [x] Tests: 14 (look 7, page 7); two deliberate breaks caught (F10 doing nothing; a style without its summary); a real apply on the desktop through the same code (Rice · Ember, the bar stayed up) and put back to Rice · KognogOS Mocha
- [x] **Javier's first run (10-11):** "only rice and macos works … colors, only mocha and 'red'. Classic, it's a disaster" → hypeForge F-67 (undo left another layout under the new stylesheet) and F-68 (light themes unreadable) fixed; **the look file** (D-4, hypeForge D-90) and `[elements]`; **the page as a two-column matrix, small buttons** (D-5); a log of every run; `scripts/look-bench.py` 113/113 (27/29 with the old undo); the real app driven by its keys on the desktop (KDE·Blue, F10, then u: back to Rice·Mocha); tests 17
- [x] **Javier's second run** — 10-13, inside Settings (D-11: the first picture shows by itself, the sharp preview in Settings; F-74 #99 fixed)

## Phase 2 · More layers (Javier: "popups, icons, fonts, and other")
- [x] **D-12 (10-17): the Rice also lists the other styles' drawn pictures** (Circuit board, Mountains, Planet and stars, Ribbons, Shards, Sky and clouds) before the solid colour, drawn in the colours in use; only the wallpaper changes. Tests 50. **Javier: "it works wonders. pass"** (10-17; he changed the colours too and the picture followed)
- [ ] Corners: straight · rounded · the style's own (`hypeforge-theme corners`, D-81), and the bar's separately from the windows' (idea, 10-10)
- [x] **Wallpaper page (D-6, 10-11):** source (theme's own · KognogOS Tier Aware / Arch Distro · my pictures · solid), fit (fill · fit · stretch · center · tile), folder + Make Folder (n), picture, half-block preview; hypeForge D-93 makes the pictures. **D-7: the preview at full quality** over the terminal (overlay.py, our own, Javier's pick; overlay-bench 13/13). Javier's run (10-11 night): folders should be browsable, every picture visible → D-8
- [x] **The Wallpaper page redesigned (D-8, Javier 2026-10-11 night; built 2026-10-13):** Source = the folder in use + **Browse (b)** (a pop-up: Enter into a folder, Backspace up, a typed path, jumps to Home · Pictures · the KognogOS wallpapers, **Use This Folder (u)**) · **Images** = every picture in it, Enter picks → the preview below (✓ on screen, ● picked) · **Fit Style** in plain names, each explained · **Apply Background (F10)** on the page. **D-9** settles the open points: the theme's own, the KognogOS backgrounds and the solid colour are the first place in Browse, "The theme's pictures"; the changes bar is the Theme Picker's. Tests 42 (two deliberate breaks caught), overlay bench 15/15 (the Browse pop-up and the Fit Style list both hide the sharp preview)
- [x] **Javier's first run (10-13):** Browse "not intuitive" → **D-10, a small file manager**: folders as a tree (The theme's pictures · Home open by default · KognogOS wallpapers · the folder in use's parent when elsewhere), the pictures of the folder under the cursor on the right, Enter on one picks it; **F-73** (#98, closed) the Images list came up empty after an apply → the page updates in place (test seen failing on the old code). Fit Style "works perfect!". Tests 44, overlay bench 15/15
- [x] **His second run (10-13, inside Settings, "98% ready"):** the first picture of an opened folder shows by itself; the preview was blurry inside Settings → **D-11**: Settings hands its terminal's cells down (hypeForge D-97), themeForge offsets the sharp preview by the pane's place and hides it on other pages. Tests 47
- [x] His look at D-11: two previews, the sharp one top-left → hypeForge **F-74** (#99, open until his check: the pane's place came as 0 0 when Settings opened on Look) → read from Settings' `pane-<n>` file as it changes. Tests 48. **#96 closed 10-13 (Javier: "perfect!!!"), #90 closed with it**
- [x] **His third run (10-13, fresh Settings):** "it is working well" — the sharp preview sits on the box inside Settings; #99 (F-74) closed
- [ ] **D-14 (12-07): the Windows drop-down, floating or tiling** (hypeForge D-130): built, tests 58 (8 new); Javier's VM test, then his desktop **(waiting on Javier)**
- [ ] **NEXT:** the next look pages (corners D-81, pop-ups, icons, fonts), the quick-switch tray icon; nightForge 1.1 (#82) in the themeForge batch
- [ ] Pop-ups, icons, fonts — each its own page
- [ ] **Launcher** (KognogOS 1.x, hypeForge D-118, 2026-10-27): the launcher as a pick of its own — the list (Javier: *"save A, as an option when we start adding theme edits"*), COSMIC's search, Spotlight, Start, Kickoff, the emblem menu, the App Library; `HYPEFORGE_LAUNCHER` / `hypeforge-sections` already open any of them on any style; the look file's `[elements] launcher` sets it
- [ ] **Status icons** (KognogOS 1.x, hypeForge D-117, 2026-10-25): the combined piece that opens Quick Settings (every style today) or separate bar icons — Wi-Fi, Bluetooth, sound, night light, printer — each on/off; hypeforge-theme places them
- [ ] The quick-switch tray icon (D-78)

- [ ] Idea (10-17, from Javier's question): when the generator changes, drop the older copy of the same picture at once instead of waiting for the 40-picture cap (today: 3 copies of Tier Aware in Mocha, 2 files from the 10-10 review no code makes)

## Phase 3 · Release
- [x] **What the package needs** written down: `docs/PACKAGING.md`, kept honest by `tests/test_needs.py` (seen failing with Pillow left out)
- [ ] Release notes, GitHub Release `themeforge-v1.0.0` (`depends=()` from docs/PACKAGING.md); the AUR only when the full themeForge is done and after Javier's local test (Javier, 2026-10-11)
