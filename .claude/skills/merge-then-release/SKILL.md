---
name: merge-then-release
description: Read BEFORE merging a finished Forge Suite branch into main, with or without a release after it. Measures against GitHub's main, waits for Javier's yes, merges without switching the live folder's branch, then hands over to forge-release if a release is due.
---

# A finished branch into main, then a release

1. **Measure against GitHub, not the local copy:** `git fetch origin`, then `git rev-list --left-right --count origin/main...HEAD` and `git log --oneline origin/main..HEAD`. (On 2026-12-14 the list said 49 commits; against origin/main it was 7.)
2. **Is it ready?** Clean tree; every commit signed (`git log --format='%h %G?' origin/main..HEAD`, all `G`); tests and the benches from `hypeforge-bench` passed; GitHub's checks green; conflicts checked with `git merge-tree --write-tree origin/main HEAD`.
3. **STOP: Javier's yes, in this chat.** Say in plain words what goes in, how many commits, and what is still unproven. His yes covers those commits only.
4. **Merge without switching branches:** the desktop runs from this folder.
   - origin/main is an ancestor of HEAD (left count 0): `git push origin HEAD:refs/heads/main`, then `git fetch origin main:main`.
   - It isn't: make the signed merge in a temporary worktree of main, run the tests there, push from there. Never force-push main.
5. **Check:** `git ls-remote origin main` is the commit you meant; `gh run list --branch main --limit 1` is green.
6. **Tidy:** take down the branch's side copy with `git worktree remove` (never `--force`), only when `git -C <copy> status --short --ignored` prints nothing and no program runs from it. Keep the branch itself unless Javier says otherwise.
7. **Release due?** An app's version-worthy change that Javier has tested → `forge-release`. hypeForge has no package yet, so it stops at the merge.
8. `forge-wrap`.
