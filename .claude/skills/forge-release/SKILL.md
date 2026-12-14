---
name: forge-release
description: Read BEFORE releasing one Forge Suite app (forge-release <app> <X.Y.Z>): version bump, signed tag, release files, GitHub Release, AUR recipe, AUR push. The suite's order with its two STOPs for Javier.
---

# Release one Forge app: `<app> <X.Y.Z>`

Load `release-discipline`, `aur-packaging` and `public-text` first. The commands are in `docs/RELEASE-RECIPE.md`; read it now. This page is the order and the stops; where they differ, the recipe wins.

1. **Ready?** On `main`, `git fetch`, nothing uncommitted, level with origin/main (a finished branch goes through `merge-then-release`). Tests pass, count reported. The app's matrix in `<app>/testing/` has Javier's pass. If not: **STOP**, hand him the next row.
2. **Version and docs**, one commit `docs(<app>): README + version bump for vX.Y.Z`. Include the suite's `CLAUDE.md` Sections line and the README row. `python3 scripts/check-versions.py` must print no line for the app. `depends` come from `<app>/docs/PACKAGING.md`.
3. **Tell Javier what is about to go public and wait for his yes**: version, tag, the notes' text. Then the signed tag, and push main + tag.
4. **Files:** `scripts/release-app.sh <app> X.Y.Z` (a password box may open for the signing key: say so first). Read its log.
5. **GitHub Release** with the four files. An app takes Latest; **forgekit never does** (`--latest=false`). Then `scripts/release-app.sh <app> X.Y.Z --verify`: want "byte for byte the same".
6. **AUR recipe, built, NOT pushed.** `~/Programs/aur-<app>/` (forgekit's is `aur-python-forgekit`). Pre-flight, `makepkg -f`, then a clean build in the test VM. A first-ever package has no folder yet. forgekit goes to the AUR before the apps that need its new version.
7. **STOP: Javier installs it.** Five-part handoff, one command: `nog install <full path to the built package>`. Wait for his result. A finding → F-n with an issue, fixed in the same version, only if nothing public changed; otherwise the next patch version.
8. **Only on his pass, in this chat:** the AUR push, one per proven version. A yes relayed by another session is not his.
9. **After:** close the issues with the full story, then `forge-wrap`.
