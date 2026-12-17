# Floating or tiling (window mode)

**What it does:** picks how new windows open. **Floating** is KognogOS's default: each new window opens
on its own, above the others, near the top-left corner of its screen, just under the bar; each next one
opens a title bar's height lower and to the right of the one before (the way Windows does it). Drag a
window by its title bar to move it, or hold **Win** and drag it from anywhere. A
**maximized** window stays put: bring it back to floating first (a double click on its title bar, or its
maximize button again), then drag it. While it is maximized, that button shows two
stacked squares instead of one. **Tiling** is the other way: each new
window takes the next free spot, side by side (Window Placement's order).

## How to switch

- **The button on the bar**, in the group with Bluetooth, network and volume (its first icon, on the left): stacked windows when floating, a grid when tiling.
  One click switches to the other mode; a small message says which one is on now.
- **Settings → Windows** (windowForge), its **Mode** page: pick Floating Windows or Tiling Windows with
  **← →**. It switches at once.

Both flip the same switch, so they always agree, and your choice stays after a restart.

## What happens to the windows already open

- **Switching to floating:** every tiled window floats right where it was, at the same size, and gets
  a title bar (minimise · maximise · close). Windows that were tabs in one spot each get a small step.
- **Switching to tiling:** the windows the floating mode floated go back into the grid. Windows that
  float for their own reasons stay floating: dialogs, the small tools in Window Rules (the calculator,
  the sound and network pop-ups, the Forge apps) and anything you floated by hand with
  **Win + Shift + Space**.
- Minimised (tucked-away) windows and full-screen ones (games, videos) are left alone either way.

**Win + Shift + Space** still floats or un-floats one window by hand, in either mode.

## Snapping a floating window to half the screen

Like KDE Plasma: on a floating window, **Win + ←** fills the left half of its screen, **Win + →** the
right half, **Win + ↑** the top half and **Win + ↓** the bottom half (title bar included, under the bar).
It stays floating, so you can drag it again. On a tiled window the arrows do what they always did: move
the focus to the window in that direction. **Win + H J K L** always move the focus.

## Settings

**Settings → Windows** (windowForge) has them all: the **Floating** page sets how far each new window opens
from the last one and whether **Win + arrows** snap; the **Tiling** page sets which spot each new window takes.

By hand: `~/.config/hypeforge/applets/layout.toml`: `mode = "floating"` or `mode = "tiling"`. No file means
floating. From a terminal: `hypeforge-layout float`, `tile`, `toggle` or `status`.
