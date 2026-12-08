# Test matrix: hypeForge window mode, floating or tiling (D-130) and themeForge's Windows drop-down (D-14)

Javier, 2026-12-07: *"Can we make by default sway, have floating windows … and in the Look settings have a way to switch to tiling? and also have an icon in the tray to switch between tiling and floating"*, then *"remember we have the Virtual Machines to test first"*.

**Where:** the test VM first (`kognog-hypeforge`, prepared by `scripts/vm-prep-window-mode.sh`; the way back is its snapshot `window-mode-before`). His desktop only after the VM passes. The code: branch `feat/hypeforge-window-mode`, commits `3fa849c` + `f1a4520` (the fix below).

**Before Javier starts (Claude):** unit tests hypeForge 407 ✅ (was 386) · themeForge 58 ✅ (was 50) · hidden bench `headless-check.py --mode tiling` ✅ and `--mode floating` ✅ · theme bench 30/30 ✅ · switch bench 16/16 ✅ (its exit code is wrong since 2026-10-10, a separate finding).

**Claude's own VM pass, first try:** two faults. (1) Only the last floated window kept the mode's tag, so a switch to tiling left the others floating. (2) One window came back full width after a switch to floating. Fixed in `f1a4520` (a tag per window; all windows float in one go, sizes checked again after 0.4 s). **Second and third try:** A1, A3, A4, A5 all right, every window tagged, sizes kept.

**Javier's first look (2026-12-07):** *"floating window appears fixed in space, I cannot drag them … They should open almost at the top left corner of the screen (over/under the bar), and free to be able to move. If I open more window applications (let's say 3) they should open slightly bottom right of the top bar of the window opened before.... same way they do in window"*. Changed: new windows open 16 px from the top-left corner and cascade 32 px from the one before; placed again once the title bar is there (the first one's title bar was off the top edge). Dragging: a fake mouse in the VM dragged two windows by their title bars, both moved (top one +300/+300; the one underneath came to the front and moved). Claude could not reproduce "can't drag": to check with Javier where he grabbed.

## A · The test VM

Open it: virt-manager → `kognog-hypeforge` → Open. It logs itself into Sway (hypeForge), the Windows 11 look.

| # | Check | What to do | What you should see | Who | Result |
|---|---|---|---|---|---|
| A1 | Floating is the default | press **Win + Enter** twice (two terminals) | each terminal opens **floating** near the **top-left corner**, under the bar, with a title bar (minimise · maximise · close); the second sits a title bar's height lower and to the right of the first. **Drag** each one by its title bar (or Win + drag anywhere): it moves | Javier | |
| A2 | The button is on the bar | look at the group with Bluetooth, network and volume (moved there 2026-12-08, his pick; it was behind Windows 11's hidden-icons arrow) | a small **stacked-windows** icon; hovering says "Windows: floating · Click: switch to tiling" | Javier | |
| A3 | One click → tiling | click the button | a message "Window mode · Tiling…"; the icon becomes a **grid**; the two terminals go side by side, no title bars | Javier | |
| A4 | Tiling for new windows | Win + Enter once more | the new terminal takes a spot beside the others (not floating) | Javier | |
| A5 | One click → floating | click the button again | message "Floating…"; icon back to stacked windows; every terminal floats **where it was**, same size, with a title bar | Javier | |
| A6 | The Look page shows the same | open Settings → **Look** | a **Windows** drop-down saying **Floating · in use**, with a line under it | Javier | |
| A7 | The Look page switches | pick **Tiling** → **Apply (F10)** | the bar's icon becomes the grid; the windows tile; the bar does **not** restart | Javier | |
| A8 | The bar's button moves the page | with Look still open, click the bar's button | within 2 seconds the drop-down says **Floating** | Javier | |
| A9 | Tools that always float stay floating | in tiling, open the calculator or a Forge app from the launcher | it still opens floating (Window Rules), and stays floating when you switch back and forth | Javier | |
| A10 | Remembered after a restart | leave it on **Tiling**, log out and back in (or restart the VM) | the bar's icon is still the grid; new windows tile | Javier | |

## B · His desktop (only after A passes)

| # | Check | What you should see | Who | Result |
|---|---|---|---|---|
| B1 | New windows float | Win + Enter: floating, centred | Javier | |
| B2 | The bar's button | the first icon in the Bluetooth · network · volume group, after the bar restarts (his "reload sway … or restart", 2026-12-08); one click switches both ways | Javier | |
| B3 | Settings → Look → Windows | switches, and follows the bar's button | Javier | |
| B4 | Three screens | a new window floats centred on the screen it opened on | Javier | |
