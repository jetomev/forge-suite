# windowForge — section rules

*A Forge Suite app (D-60): how windows open and where they go, for hypeForge. Read the suite's `CLAUDE.md` first; this file adds what is particular here.*

- **One job: window behaviour** (hypeForge D-66, Javier 2026-10-09: *"windows is another Forge app. I like atomized solutions."*). The floating or tiling switch, the floating options, Window Placement's screens and fill order; Window Rules later. Workspaces stay workspaceForge's, the look stays themeForge's.
- **windowForge edits hypeForge's applet settings; the applets keep doing the work** (like workspaceForge): `~/.config/hypeforge/applets/layout.toml` (the mode and the floating options, shared with the bar's button through `hypeforge/applets/common/hfmode.py`) and `placement.toml` (Window Placement). After a write it tells the applet (`hypeforge-layout float|tile`, `hypeforge-placement reload`).
- **The fill order is a list of screens; the spot follows** (D-2): a screen's first window takes the whole screen, its second the right half, its third the bottom right. So a saved order is always one Window Placement can follow.
- **A design is approved by Javier, screen by screen, before code is written** (`docs/design/`, built by `build-drawings.py` + `build-page.py`, every drawing checked at 100 columns).
- **Built on forgekit, the nightForge / workspaceForge look;** keys from the menu, buttons "Words (key)", quitting with unsaved changes asks; `--hypeforge` for hypeForge Settings.
- **Where it runs, said everywhere** (README, GitHub, kognogos.org, AUR): hypeForge on Sway; any terminal, a plain text console too; written for KognogOS.
- **Test in the VM `kognog-hypeforge` before the desktop**; never drive test windows on Javier's real desktop (hypeForge D-130 lesson).
- Decisions in `docs/DECISIONS.md` (D-n). Versioning: tags `windowforge-vX.Y.Z`, AUR `windowforge` after Javier's local test.
- **Run and test:** `python3 main.py`. Tests: `python3 -m unittest discover -s tests -t .`
