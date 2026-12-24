# Forge Suite — repository rules

*One repository for every Forge app (D-60). Each app is a section with its own `CLAUDE.md`, `TODO.md`, `docs/DECISIONS.md` — read the section's own rules before working in it.*

- **Sections:** `hypeforge/` (the desktop), `displayforge/` (screens, 1.1.4), `forgekit/` (the foundation, 0.10.0), `sudoforge/` (passwords, 1.0.1), `walletforge/` (saved logins, in design since 2026-10-07), `windowforge/` (how windows open and where they go, 1.0.0), `workspaceforge/` (workspaces, 1.0.0), `nightforge/` (the night light, 1.1.1), `defaultappsforge/` (which app opens what, 1.0.0), `themeforge/` (the look, 0.1.0, since 2026-10-11), `alacrittyforge/` (Alacritty's settings, 1.1.1, moved in 2026-10-22), `bitlaforge/` (solo mining, 1.1.1, moved in 2026-10-22), `nogforge/` (packages on nog, 1.6.0, moved in 2026-10-22), `grubforge/` (the boot menu, 2.2.2, moved in last, 2026-10-22). Every shipped Forge app lives here now; **nog and mindForge stay their own repositories** (Javier, 2026-10-05).
- **Every app keeps its own version, tags `<app>-vX.Y.Z` and AUR package.** How one ships, step by step: `docs/RELEASE-RECIPE.md` (release files from `scripts/release-app.sh`, reproducible since 2026-10-22).
- **New Forge apps are born here**, as a new section — never a new repository.
- **The commit hook** runs each section's checks: `git config core.hooksPath hypeforge/scripts/hooks`.
- Commits name their section: `feat(hypeforge/…): …`. Every commit signed.

## How this room works
@~/Programs/project-rooms/WORKFLOW.md

- **Skills of this room** (`.claude/skills/`): `forge-release` (ship one app) · `merge-then-release` (a finished branch into main, then a release if one is due) · `forge-new-app` (a new section) · `hypeforge-bench` (which hidden benches a change must pass) · `forge-wrap` (end a piece of work).
- **A branch is named after its work:** `feat/<app>-<what>`, `fix/<app>-<n>`. Count "ahead of main" against `origin/main` after a `git fetch`, never against the local copy.

## Rules with their words (moved from memory, 2026-11-09)
- **App names** (Javier, 2026-09-26): "BitlaForge is also a mistake we are dragging. All ForgeKit apps have to be named [n]ameKit, please document this." What he meant, his answer on the Home Desk (hype-05, 2026-12-24): "[n]ameKit? windowForge for example. [w]indow is the name, name with small caps all. The "Kit" in this case is [F]orge, with the kit name is Caps." In practice: the app's own name all in small letters, then `Forge` with a capital F: windowForge, bitlaForge, themeForge. Package names, commands, folders and tags stay all lowercase (`bitlaforge`).
