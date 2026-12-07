# Floating or tiling (window mode)

**What it does:** picks how new windows open. **Floating** is KognogOS's default: each new window opens
on its own, above the others, centred on its screen (each next one a little lower and to the right, so
none hides another exactly), and you drag it wherever you like. **Tiling** is the other way: each new
window takes the next free spot, side by side (Window Placement's order).

## How to switch

- **The button on the bar**, next to the clipboard: stacked windows when floating, a grid when tiling.
  One click switches to the other mode; a small message says which one is on now.
- **Settings → Look** (themeForge): the **Windows** drop-down, then **Apply (F10)**. Switching only the
  windows doesn't restart the bar.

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

## Settings

`~/.config/hypeforge/applets/layout.toml`: `mode = "floating"` or `mode = "tiling"`. No file means
floating. From a terminal: `hypeforge-layout float`, `tile`, `toggle` or `status`.
