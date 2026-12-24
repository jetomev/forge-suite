# windowForge — changelog

*Newest first.*

### 1.0.0 — December 24, 2026 · how your windows open, and where they go ([#141](https://github.com/jetomev/forge-suite/issues/141))

The first release.

- **Mode:** floating or tiling for the whole desktop. It acts at once, through the same switch as the button on hypeForge's bar, and the open page follows that button.
- **Floating:** the step from one new window to the next (24, 32 or 48 px), and Win + arrows snapping on or off. Both act at once.
- **Tiling:** pick a screen, click where the next window goes (D-9). Only spots that Window Placement can follow are offered. Undo Last, Clear This Screen, Start Over; Window Placement on or off; which monitor is which. This page replaced a first version built around a list, which was too hard to work out in real use.
- **Saving:** F10 shows the screens before and now, keeps a backup of the old order, writes the file and has Window Placement read it again. Quitting with something unsaved asks.
- **Inside hypeForge Settings** as its Windows page (`--hypeforge`: no Quit of its own). A manual (Help → Manual).
- **Not in 1.0:** rules for single apps ("this app always floats"), planned for a later version.
- Tests: **29**. Three of them check windowForge against hypeForge's own code, so they run in the repository and are skipped in the release files.
