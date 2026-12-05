# Test Matrix for hypeForge v0.6.0 — issue #83 (the frost: a see-through, blurred bar on the SwayFX login)

*Built Wed 12/02/2026 on the fix day (D-340), on the local branch `fix/83-frost` (code 8b268be, plus the blur fix of Thu 12/03/2026, code 907fc93), in the test copy `~/Programs/test-copies/forge-suite-83`. Your desktop is not changed. Nothing is pushed until Javier has tested it. §1 is Claude's; §2 is Javier's; §3 is the checkers'.*

**The fault ([#83](https://github.com/jetomev/forge-suite/issues/83)):** approved for macOS (MA-5, D-74), also part of KDE, COSMIC and the Rice's FX look: the bar should be see-through and blurred ("frosted") on the SwayFX login. It was never built, because plain Sway and the FX login share the bar's files, and a see-through bar without SwayFX's blur looks washed out.

**The fix:** each look now also writes a small "frost" file: the bar's colours again, see-through, by how much the style asks (macOS's menu bar 72 %, its Dock 62 %; KDE 86 %, and the Windows 11 look too (#83 doesn't name it; same rule, its own setting asks for 86 %); COSMIC 90 %; the Rice's islands 82 %). The bar reads it only when it finds itself running on SwayFX. Classic and Mac OS 9 stay solid. The issue also asks for see-through pop-ups: not covered here, only the bar, the Dock and the menu bar. Plain Sway reads nothing new.

**The blur (found and fixed Thu 12/03/2026):** on Wednesday the bar was see-through but not blurred (row 1.12). The reason: the settings asked SwayFX to blur a bar called "waybar", but macOS's bars are called "menubar" and "dock", and COSMIC's "panel" and "dock", so the request reached nobody. Now each bar is asked for by its own name, and it blurs (row 1.13). Still open from #83: the see-through pop-ups.

**Read this first:** you took the FX login off the login screen on D-114 ("we can remove also hypeForge FX"). SwayFX is still on this computer, but nothing starts it. So the frost only shows if the FX login comes back. That's your call, on the needs-you list of Thu 12/03/2026: keep this frost for when the FX login comes back, with #83 open for the pop-ups; or drop the frost altogether, and #83 closes as not needed. This sheet shows it with pictures from a hidden SwayFX screen instead.

## §1 · Claude, before handing over

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 1.1 | All of hypeForge's automatic tests | none fail, none lost | **PASS** | run by Claude Wed 12/02/2026 11:19 AM: 397 passed (386 before, 11 new); 398 since the blur fix (row 1.13) |
| 1.2 | The new tests catch the missing frost | they fail on today's code | **PASS** | on main (d3768e0): all 11 fail |
| 1.3 | The frosted styles' bars go see-through; Classic and Mac OS 9 don't | as said | **PASS** | every style, KognogOS Mocha |
| 1.4 | The bar tells SwayFX from plain Sway | by SwayFX's own answer | **PASS** | asked a hidden SwayFX 0.6 on Wed 12/02/2026: its answer has a "sway_original_version" field plain Sway never sends (my first guess, the word "swayfx", was wrong, and the picture caught it) |
| 1.5 | The frost wins over the style's colours | the later colour counts | **PASS** | checked in GTK itself: a colour named twice, across two files, takes the second |
| 1.6 | Pictures: today's bar vs the frosted one on SwayFX, macOS · Light Gray | solid vs see-through | **PASS** | menu bar 231 → 173, Dock 238 → 155 (the dark wallpaper shows through); plain Sway stays 231 |
| 1.7 | Your real desktop untouched by all of it | the bar on your screens not restarted, no frost file in your settings | **PASS** | your bar still the one started Tue 12/01/2026 9:21 PM |
| 1.8 | The frost on a real FX login, on your screens | see-through, blurred bar | **CANNOT TEST**: the FX login is off the login screen (D-114); bringing it back needs a password and your yes |
| 1.9 | Light themes over a dark wallpaper | text stays readable | **CANNOT TEST** by the readability checks (they test solid bars). In the Light Gray picture the bar turns mid-gray and the black text is still readable, but less crisp: your eye decides (row 2.2) |
| 1.10 | The picture viewer opening on your screen | imv opens it | **CANNOT TEST**: I didn't open windows on your screens; the pictures were made and checked |
| 1.11 | Nothing on main, nothing pushed | local branch only | **PASS** | |
| 1.12 | The blur, over a checkerboard behind the bar (macOS · Light Gray, hidden SwayFX) | the squares soft under the menu bar and the Dock | **FAIL** | run twice by Claude; the second run's picture replaced the first and was made Wed 12/02/2026 11:46 AM (its file time). The second run had SwayFX's "blur only the wallpaper" on: the squares showed through sharp both times (`logs/frost-checker-dock.png`, the second run). See-through works; blurred does not show. **Fixed Thu 12/03/2026: see 1.13** |
| 1.13 | The blur again, each bar asked for by its own name (macOS, COSMIC, KDE, Windows 11 and the Rice, Light Gray, hidden SwayFX, same checkerboard) | the squares blurred away under the bars | **PASS** | run by Claude Thu 12/03/2026, the two pictures kept are from 7:50 AM (their file time): blurred to one even color in all five, corners clean. Kept: macOS's menu bar and Dock (`logs/frost-blur-menubar.png`, `logs/frost-blur-dock.png`); the other three looks were looked at, their pictures not kept. All automatic tests: 398 passed (397 before, 1 new; the new one fails without the fix) |

## §2 · Javier

How it goes: copy the line into your terminal, press Enter, wait about 15 seconds, and a picture opens (Q closes it). Mark the row yourself: **Pass**, **Fail** or **Not sure**. Nothing to paste back. Lines 2.1 to 2.3 each start a hidden screen of their own; 2.4 and 2.5 only open pictures already made. Nothing on your screens changes. Claude ran 2.1 to 2.3 Thu 12/03/2026 8:07 AM, after the blur fix, and looked at each picture: all as the rows say (the picture viewer itself wasn't opened). If no picture opens, the line still made it: it's in `~/Programs/test-copies/forge-suite-83/hypeforge/logs/`, named `try-83-old-…png`, `try-83-new-…png` or `try-83-plain-…png`; open it from there.

| # | Step | Line to copy | You should see | Pass / Fail / Not sure | Notes |
|---|---|---|---|---|---|
| 2.1 | **The old fault:** today's bar, on SwayFX | `bash ~/Programs/test-copies/forge-suite-83/hypeforge/scripts/try-83.sh old` | macOS in Light Gray: the menu bar at the top and the Dock at the bottom are solid light gray | Pass | solid means the old fault shows: mark Pass |
| 2.2 | The frosted bar, on SwayFX | `bash ~/Programs/test-copies/forge-suite-83/hypeforge/scripts/try-83.sh new` | the same, but the menu bar and the Dock are see-through: the dark wallpaper shows through them, grayer; the text still reads. | Pass | is it readable enough? say so in Notes |
| 2.3 | The same bar on plain Sway (your everyday login) | `bash ~/Programs/test-copies/forge-suite-83/hypeforge/scripts/try-83.sh plain` | solid light gray again, like 2.1 | Pass | plain Sway never frosts |
| 2.4 | The blur: the Dock over a blue and white checkerboard | `imv ~/Programs/test-copies/forge-suite-83/hypeforge/logs/frost-blur-dock.png` | the squares are sharp around the Dock, and no squares show behind it: only one even pale lavender | Pass | Q closes it; the picture is from Thu 12/03/2026 7:50 AM |
| 2.5 | The same for the menu bar | `imv ~/Programs/test-copies/forge-suite-83/hypeforge/logs/frost-blur-menubar.png` | no squares show behind the menu bar either: only the same even pale lavender, with the sharp squares just below it | Pass | Q closes it; the picture is from Thu 12/03/2026 7:50 AM |

## §3 · Checkers (Sam, Legolas)

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 3.1 | Sam: the change does what #83 asks, nothing more | see-through, blurred bar on the FX login only, per style, plain Sway untouched | | the FX login itself is not brought back (D-114) |
| 3.2 | Legolas: every row in §2 is one plain step, its line, one thing to see | a row about the old fault; nothing sends, pays or deletes | | the lines write only pictures and logs in the test copy |

## Handoff notes (Claude's, not for the rows)

- The line logs to `~/Programs/test-copies/forge-suite-83/hypeforge/logs/try-83-latest.log`; the pictures sit beside it. A style and theme can follow the mode, e.g. `try-83.sh new kde kognogos-mocha`.
- New for the picture tool: `style-preview.py --fx` (SwayFX on the graphics card; it has no software drawing).
- Docs (THEME.md still says "Not yet: the frost") change after approval, per the docs rule.
