#!/usr/bin/env python3
"""Every Forge app says one version everywhere (room review H6, 2026-12-13).

For each section with a `<app>/<app>/__init__.py` `__version__`, compare it with:
  - `<app>/pyproject.toml` `version = "…"` (when there is one)
  - the `Version: X.Y.Z` / `Version X.Y.Z` line in `<app>/README.md` (and its badge), when there is one
  - the suite's `CLAUDE.md` Sections line, `` `<app>/` (…, X.Y.Z `` (when it names a version) — a WARNING only:
    that file is the rules' home and changes with Javier's yes, so a stale number there never blocks work

Run by the commit hook (hypeforge/scripts/hooks/pre-commit). A disagreement stops the commit and says
which file says what. A version bump touches every surface in one commit (docs/RELEASE-RECIPE.md §2),
so this can only fail on a surface that was forgotten.

    python3 scripts/check-versions.py      exit 0 = they agree; 1 = the differences are printed
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VER = r"(\d+\.\d+\.\d+)"


def code_version(app):
    init = ROOT / app / app / "__init__.py"
    if not init.exists():
        return None
    m = re.search(r'^__version__\s*=\s*["\']' + VER, init.read_text(), re.M)
    return m.group(1) if m else None


def others(app):
    """(where, version) for every other surface that names this app's version."""
    found = []
    py = ROOT / app / "pyproject.toml"
    if py.exists():
        m = re.search(r'^version\s*=\s*"' + VER, py.read_text(), re.M)
        if m:
            found.append((f"{app}/pyproject.toml", m.group(1)))
    readme = ROOT / app / "README.md"
    if readme.exists():
        text = readme.read_text()
        for m in re.finditer(r"^Version:?\s+" + VER, text, re.M):
            found.append((f"{app}/README.md (Version line)", m.group(1)))
        for m in re.finditer(r"badge/[Vv]ersion-" + VER, text):
            found.append((f"{app}/README.md (badge)", m.group(1)))
    suite = ROOT / "CLAUDE.md"
    if suite.exists():
        m = re.search(r"`" + re.escape(app) + r"/` \([^)]*?, " + VER, suite.read_text())
        if m:
            found.append(("CLAUDE.md (Sections line)", m.group(1)))
    return found


def main():
    bad, warn = [], []
    apps = sorted(p.name for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith("."))
    checked = 0
    for app in apps:
        v = code_version(app)
        if not v:
            continue
        checked += 1
        for where, other in others(app):
            if other != v:
                (warn if where.startswith("CLAUDE.md") else bad).append(f"  {app}: the code says {v}, {where} says {other}")
    if warn:
        print("check-versions (warning only — the suite's CLAUDE.md is changed with Javier's yes):")
        print("\n".join(warn))
    if bad:
        print("check-versions: a Forge app says two versions —")
        print("\n".join(bad))
        print("  Fix the stale surface (RELEASE-RECIPE §2: the version in every surface, one commit).")
        return 1
    print(f"check-versions: {checked} apps, one version each")
    return 0


if __name__ == "__main__":
    sys.exit(main())
