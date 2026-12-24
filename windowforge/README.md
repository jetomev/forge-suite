<p align="center">
  <img src="../hypeforge/assets/kognogos-emblem.png" alt="KognogOS emblem" width="96">
</p>

<p align="center">
  <img alt="windowForge release" src="https://img.shields.io/github/v/release/jetomev/forge-suite?filter=windowforge-*&label=release&style=flat-square&labelColor=313244&color=a6e3a1">
  <a href="https://aur.archlinux.org/packages/windowforge"><img alt="windowForge on the AUR" src="https://img.shields.io/aur/version/windowforge?label=AUR&style=flat-square&labelColor=313244&color=a6e3a1"></a>
  <img alt="Sway" src="https://img.shields.io/badge/for-Sway-89b4fa?style=flat-square&labelColor=313244">
  <img alt="License: GPLv3" src="https://img.shields.io/badge/license-GPLv3-a6e3a1?style=flat-square&labelColor=313244">
  <img alt="Built by a human and an AI" src="https://img.shields.io/badge/built%20by-human%20%2B%20AI-f9e2af?style=flat-square&labelColor=313244">
</p>

# windowForge

**How your windows open, and where they go.** Floating windows you move around freely, or tiling windows that each take a spot on the screen, in the order you choose. You pick a screen, click where the next window goes, and save.

**Made for KognogOS's hypeForge desktop on Sway. A terminal app: any terminal, even a plain text console with no graphical session.** Details in [Where it runs](#where-it-runs).

## What it does

- **Mode:** floating or tiling, for the whole desktop. It switches at once, and it is the same switch as the button on hypeForge's bar: change one, the other follows.
- **Floating:** how far each new window opens from the last one, and whether Win + arrows snap a window to half of its screen.
- **Tiling:** pick a screen, then click where window 1 goes, then window 2, and so on. A screen's first window fills it; the next ones share it, up to four on a screen. **Undo Last**, **Clear This Screen** and **Start Over** when you change your mind.
- **Saves with a before and after picture**, and a backup of the old order first. The next window you open follows the new order; open windows stay where they are.

It does **one** job on purpose: workspaces, and which apps open on them, belong to [workspaceForge](../workspaceforge/).

## How it looks

| Tiling: click where the next window goes | Saving: before and now |
|---|---|
| ![The Tiling page](docs/screenshots/tiling.png) | ![The save window](docs/screenshots/save.png) |

| Mode | Floating |
|---|---|
| ![The Mode page](docs/screenshots/mode.png) | ![The Floating page](docs/screenshots/floating.png) |

## Where it runs

- **Desktop:** made for **KognogOS's hypeForge desktop on Sway**. It edits the settings of hypeForge's Layout and Window Placement helpers, which do the work; without hypeForge there is nothing for it to set up.
- **Terminal:** it is a terminal app. It runs in any terminal window, and also on a **plain text console (a tty) with no graphical session**: there it edits the settings for your next login.
- **Distribution:** written for **KognogOS** (Arch-based). It needs only Python, Textual, Rich and forgekit, so it can run on other Linux distributions, but hypeForge itself is only on KognogOS today.

## Install and run

On KognogOS or Arch, from the AUR once the package is there (the badge above shows its version):

```
yay -S windowforge
```

Then `windowforge`, or the **Windows** page of hypeForge Settings. From the source: `python3 main.py` in this folder. **Everything it needs**, with why, is in [docs/PACKAGING.md](docs/PACKAGING.md).

## Status

**1.0.0, December 24, 2026.** Mode, Floating and Tiling. What changed: [docs/CHANGELOG.md](docs/CHANGELOG.md) · what's next: [docs/ROADMAP.md](docs/ROADMAP.md) · decisions: [docs/DECISIONS.md](docs/DECISIONS.md) · tests: [testing/](testing/) · the list: [TODO.md](TODO.md).

## License & credits

GPLv3. Built by a human and an AI (Claude), part of the [Forge Suite](../), on [forgekit](../forgekit/). The work itself is done by hypeForge's Layout and Window Placement helpers; thanks to the Sway project, whose window handling makes all of it possible.

*Claude and Claude Code are trademarks of Anthropic. Kognog Labs is not affiliated with or endorsed by Anthropic.*
