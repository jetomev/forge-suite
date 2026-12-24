# windowForge — decisions

*Newest first. Each one says what was decided, by whom, and why.*

## 2026-12-24

### D-9 · The Tiling page: pick a screen, click where the next window goes (Javier, 24 December, in chat)
Trying the page on his desktop with three screens: *"I deleted all settings to create them from scratch. Window 1 in middle screen full screen first. Window 2 wanted to place right to Window 1 in middle screen after, but can't do not know how to. It is not intuitive. We need a simpler way to do it, like: \* Something to select on which screen we are working \* Then we can add windows and say what position goes. But most be simple UI."* Shown a drawing of the new page: *"go"*.
- The list of windows and its keys (Space, + -, a, d) are gone. The page has the screens to pick, one big drawing, the free spots as buttons, Undo Last, Clear This Screen, Start Over, Save.
- The second window goes Left, Right or Below, the words for what D-4's rule does. Only spots Window Placement follows are offered; a test walks every way of filling a screen. The file and Window Placement are unchanged.
- "Back to my saved order" (D-4) stays: **r**, or Discard Changes.
- The Mode page's choice sits under its label: in a narrow pane "Tiling Windows" was cut off.

## 2026-12-16

### D-8 · The open page follows the bar's button; its own page in hypeForge Settings (Claude, finishing D-1)
- **Settings → Windows** runs windowForge; Home has a Windows card (the mode, and what that mode does). themeForge's drop-down is gone (themeForge D-15).
- The Mode page said "change one, the other follows", but the page read the file only when it opened. Worse: with the page open, a click on the bar's button and then a change of the step wrote the old mode back into the file. Now the page reads the file every 2 seconds, and a floating option is always changed on top of what the file says. Two tests, both seen failing on the old code.

## 2026-12-08

### D-7 · The "_" button and a program's own minimize keep tucking in floating mode; double bars fixed for good; the double click works (Javier, 8 December, on the room page)
Asked on the room's To-Do page:
- **The "_" button:** *"Keep them tucking"*, with his note: *"those still minimize apps, which show in the bottom bars, but not on the top bars, which show the tucking icon"*. So in floating mode our title bar's "_" and a program's own minimize button (patch 6) still tuck a window away, the way minimizing works anywhere; the window comes back from the taskbar. Only the hand-made tuck (middle click, the menu's "Tuck away") is gone there (D-6).
- **Double bars (#144):** *"Yes, fix it that way"*: the window watcher learns the programs that always draw their own bar (Chrome, Claude Desktop, more as found) and never gives them ours. Test computer first, then his desktop.
- **Double click on our own title bar:** *"Works"* (#142).

### D-6 · Floating mode: no tuck-away by hand either; a double click on the title bar maximizes (Javier, 8 December, in chat)
Asked whether the manual tuck-away (a middle click on the title bar, the window menu's "Tuck away") stays in floating mode: *"tuck-away in floating: no"*. And, new: *"in floating, in the top bar double click should maximize the window, and then when maximize double click should bring it to floating again."* So in floating mode the middle click does nothing and the window menu has no "Tuck away" (both stay in tiling mode); a double click on our title bar runs the title bar's maximize button, a second double click puts the window back where it was. Built in hypeForge as D-131 (our Sway's patch 7). His answer on the "_" button and a program's own minimize: D-7.

### D-5 · The design is approved (Javier, 8 December, in chat)
On the redrawn page (Floating, Tiling 2x2, How a screen fills, Save with pictures): *"yes! they look good! let's go!"* The design page is done; per his rule it comes down once answered (the drawings stay here in `docs/design/`). Building starts.

### D-4 · How a 2x2 screen fills, and the undo button (Javier, 8 December, round 2 on the page)
*"1. Solo window - full screen 2. Solo window: if next window is to the top-left, or top-right it pushes the solo window to the opposite side right or left, and both fill right or left top to bottom. 3. Solo window: next window is to the bottom-left or bottom-right it pushes the solo window to the top and the new one opens on the bottom, and they cover horizontally the window left to right respectively top or bottom. 4. Next ones, well they open where they go, and they push their respective neighbor right or left."* So the first window on a screen has no quarter of its own: it ends in whichever is left over. Drawn step by step on the design page (How a screen fills) for his check. Q7: **keep "Back to my saved order"** (puts the last saved order back).

### D-3 · Javier's review of the design page, round 1 (Javier, 8 December, on the page)
**Answered:** three pages, *"Mode the switch, floating (its options), tiling (its options - including placement)"* (Q1) · the switch acts at once (Q2) · which monitor is screen 1/2/3 on the Tiling page (Q5) · Settings page **Windows** under Look (Q8) · Window Rules in a later version (Q9) · 0.1.0 → 1.0.0 → AUR (Q10).
**Mode drawing:** *"Great as is."*
**Floating drawing:** *"1. Where windows open: text next to it over the other not under. Your pick text, not needed, no one needs to know. 2. Step to the next one? nice 3. Win + arrows snap: make it an on/off switch, some people maybe want to use those shortcuts for something else 4. Tuck away: No. There is no real grid, it is just snapping. New windows open on top of others, clicking on windows bring them to the front, and the others to the back, no minimizing."*
**Tiling drawing:** *"Love that windows are going to appear here. make the windows a 2x2 grid all, please. Then the order, yes given by people as they like. Let's see how people like it."* This replaces D-2 (screen only, spot follows): people set the order freely.
**Save drawing:** *"OK. But showing the actual windows here and the grids will be more friendly."*
**Not clear yet, to explain again:** Q6 (saving) *"Not sure what you mean… unless you can explain better."* · Q7 (the 10/07 Order button) *"What? I don't get it."* · Q3, Q4 answered in the drawings above.

### D-2 · *(replaced by D-3: the order is set freely)* The fill order is a list of screens; the spot follows (Claude, in the design for Javier's review)
Window Placement (hypeForge D-50) fills a screen in one fixed sequence: the whole screen, then the right half beside it, then the bottom of the right half, and it only uses a spot once the spots before it on that screen are taken. So the order you can edit is the order of the screens: a screen's first appearance in the list is its whole screen, the second its right half, the third its bottom right, up to three. Fewer is fine (a screen listed once is never split). An order saved this way is always one Placement can follow; nothing can be set that it would silently skip. Question 4 on the design page.

### D-1 · windowForge: the Windows Forge app of hypeForge D-66 (Javier)
*"the floating/tiling switch, it should be something we should add also to hypeForge Settings… adding Window Behavior, and inside of it first of all the switch for either Floating Windows or Tiling Windows. And then for each, options based on what we are allowing them to do."* hypeForge D-66 (2026-10-09) had set windows aside as their own Forge app, never named. Javier, 2026-12-08: **"windowForge, yes"**, and **"They move to this new app, leave themeForge once done"**: the Windows drop-down of themeForge's Theme Picker (themeForge D-14) moves here. Issue #141.
