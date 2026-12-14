---
name: forge-wrap
description: Read when a piece of work in forge-suite ends (Javier says wrap, or a piece is finished). The suite's own places for the six surfaces, on top of the global room-wrap skill.
---

# Wrap a piece of Forge Suite work

Load `room-wrap` and follow its steps. Here is where each one lands in this repository:

- **TODO.md:** the section's list **and** the suite's, saying the same thing. Finished items move to `docs/DONE-YYYY-MM.md` next to the list they came from. `bash hypeforge/scripts/status.sh` must still read hypeForge's list, so keep its `## Phase N · Name` headings.
- **Section pages that move with the work:** `docs/DECISIONS.md` (a new D-n), `docs/PACKAGING.md` (a new import or program), hypeForge's `docs/THEME.md` and `applets/help/guide/`. The commit hook only warns about the last two.
- **Memory:** `project_hypeforge.md` / `project_<app>.md` in `~/.claude/projects/-home-jetomev/memory/`, and its MEMORY.md line. Use the Edit tool; shell writes are refused.
- **GitHub:** only this piece's files, commit named for its section, signed; push the branch. **Main only with Javier's yes** (`merge-then-release`). Issues commented or closed with the full story.
- **Vault:** the `hypeForge` folder for the desktop and the suite, the app's own folder when it has one; next number. Then the two link scripts.
- **kognogos.org:** only an app approved to be public, and only when its card changed (the site is in the homelab repository: tell Javier, its own room publishes).
- **AUR:** only through `forge-release`.

Show the six surfaces as `room-wrap` says, each ✅ ⬜ or —, and ask when the ⬜ ones happen. Also say whether anything waits for his next login (the tray always does).
