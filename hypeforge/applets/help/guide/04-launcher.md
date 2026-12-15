# App Sections — the launcher (applet 4)

**What it does:** **Win** on its own (press and let go), or a click on the **KognogOS emblem** at the left of the bar,
opens the launcher, right under the emblem; press again to close it. Its first screen lists **Favorites**,
the **groups** every desktop uses — Development, Games, Graphics, Internet, Multimedia, Office, Settings,
System, Utilities (and Education, Science or Other once something belongs there) — then **All apps**
and **Help & Keys** — apps only. Lock, log out,
reboot and shut down are on the bar's **⏻** button.

**On which screen:** Win opens it where your mouse is; the emblem opens it on that bar's screen.

**Every style keeps its own launcher on Win:** (Win + Space is the Quick Search, next page.) Win + any other key, a click or a drag (moving a window) never opens it. Windows 11 opens **Start**, KDE opens **Kickoff** (the apps as a list with a line about each), Mac OS 9 the **emblem menu** as a list (its groups open their own list), COSMIC **a search box near the top of the screen** (every app; type to narrow it, Enter opens it), macOS **Spotlight** (the same search, wider, a third of the way down), **the Rice the App Library** (below; its emblem opens it too); Classic opens this one.

**On COSMIC, the App Library** (on macOS: **Launchpad**, the grid button at the start of the Dock) opens from **Applications** on the top panel or the grid button on the dock: every app as a grid, your groups as folders along the bottom; a click on an app opens it on its own workspace.

## How to use it

- **Type** to search every app straight away, then **Enter**.
- **Pick a group** to see its apps. Every app is in the group it says it belongs to (its own
  launcher entry carries that), so a new app you install shows up where you'd look for it.
- **Where it opens:** on its own workspace, **however you pick it** — from its group, by typing its
  name, from Favorites or All apps. Each workspace lists its apps (see Workspaces, page 2): Steam
  and the games on Gaming, Chrome on Daily, the system monitors on Monitoring… The screens switch
  there first, then the app opens. An app on no list opens on the screen you are on. Window
  placement then puts it in its spot.
- **Settings** starts with **hypeForge Settings**, the control centre, then every setting:
  displayForge, nogForge, grubForge, alacrittyForge, printers, network, and the rest.
- **All apps** lists everything. **Back** returns to the first screen; **Esc** closes.
- **Win + D** is the plain search, without sections.

## Favorites on the bar

**Favorites** on the top bar (right of **Workspaces**) — or **Win + F** — drops down the same
apps, each with its icon: **click one** to open it; click the button again (or **Esc**) to close the list.
The list follows the `favourites` setting below — after changing it by hand, run
`hypeforge-sections bar` (it also runs at every login).

## Settings

`~/.config/hypeforge/applets/sections.toml`

- `enabled = true / false` (off: Win opens the plain search)
- `favourites` — your apps at the top, in your order

The emblem's picture: `~/.config/hypeforge/bar/launcher.png` — put any picture there to change it.
- one `[[section]]` per group: `name`, `icon`, `workspace`, `categories` (the standard kinds it
  holds), `apps` (only for apps that declare no kind); `other = true` marks the catch-all
- `claim_order` — when an app says several kinds, the first group here wins (Settings over System,
  Games over Internet)
- `[workspaces]` — an app's own workspace, over its group's
- `[power]` — what the bar's ⏻ menu runs for Lock, Log Out, Reboot and Shut Down

The launcher's look (colours, size, corners): `~/.config/sway/fuzzel/fuzzel.ini`.
