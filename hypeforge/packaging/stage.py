#!/usr/bin/env python3
"""hypeForge's package: copy what a computer needs, without anything that belongs to the test desktop.

    python packaging/stage.py <folder>      <folder> becomes the package's root (usr/share/hypeforge, usr/bin, …)

The repository's own files stay as the test desktop runs them: paths into the Forge Suite folder, its three
screens, its keyboard. This script rewrites those for a package. Every rewrite must find its line, and the
result is searched afterwards: a leftover stops the build, so a change in the repository can't slip through.
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SHARE = "/usr/share/hypeforge"

FOLDERS = ["applets", "assets", "styles", "themes",
           "sway/waybar", "sway/fuzzel", "sway/gtklock", "sway/swappy", "sway/cliphist", "sway/mako"]
FILES = ["sway/config", "sway/config-buttons",
         "sway-hypeforge/hypeforge-session", "sway-hypeforge/hypeforge-first-login"]
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", "*.test", "preview.png")

# commands other programs call by name (udiskie, the network menu), and the ones the guide tells people to type
COMMANDS = {
    "hypeforge-drives": "applets/drives/hypeforge-drives",
    "hypeforge-help": "applets/help/hypeforge-help",
    "hypeforge-layout": "applets/layout/hypeforge-layout",
    "hypeforge-nmtui": "themes/nmtui/hypeforge-nmtui",
    "hypeforge-settings": "applets/settings/hypeforge-settings",
    "hypeforge-theme": "applets/theme/hypeforge-theme",
}
# menu entries no other package brings: they go to the system's folder. The rest have an entry of their own
# there already, so hypeforge-first-login puts ours in the person's folder, where it wins.
OWN_ENTRIES = ["hypeforge-help", "hypeforge-settings", "displayforge", "nightforge", "workspaceforge"]
HOME_ENTRIES = ["alacrittyforge", "bitlaforge", "claude-terminal", "defaultappsforge", "fresh", "grubforge",
                "mc", "nogforge"]

# apps that exist only on the test desktop
PERSONAL_APPS = ["chrome-hnpfjngllnobngcgfapefoaidbinmjnm-Default", "chrome-mjoklplbddabcmpepnokjaffbmgbkkgg-Default",
                 "net.lutris.battlenet-1", "Sim Companies", "World_of_Warcraft_Pi5"]

REPO_PATHS = re.compile(r"(?:~|\$HOME|\$\{HOME\}|/home/jetomev)/Programs/forge-suite/hypeforge(?=/)")
LEFTOVERS = re.compile(r"Programs/forge-suite|/home/jetomev|\bDP-\d|25\.77|80\.19|tphome|xkb_variant intl|"
                       + "|".join(re.escape(a) for a in PERSONAL_APPS))


class StageError(Exception):
    pass


def text_of(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def change(path: Path, pattern: str, new: str, count: int = 1) -> None:
    """Replace exactly `count` matches, or stop: the repository's file moved on and this script must follow."""
    text, found = re.subn(pattern, lambda m: m.expand(new), path.read_text(encoding="utf-8"), flags=re.M)
    if found != count:
        raise StageError(f"{path.name}: expected {count} of {pattern!r}, found {found}")
    path.write_text(text, encoding="utf-8")


def is_comment(line: str) -> bool:
    return line.lstrip().startswith(("#", "//", ";", "*"))


def leftovers(share: Path) -> list[str]:
    """Working lines that still speak of the test desktop. Notes and explanations (comments, and the
    descriptions inside the Python programs) may name it: they change nothing."""
    out = []
    for path in sorted(p for p in share.rglob("*") if p.is_file()):
        text = text_of(path)
        if text is None:
            continue
        is_python = path.suffix == ".py" or text.startswith("#!/usr/bin/env python3")
        for n, line in enumerate(text.splitlines(), 1):
            hit = LEFTOVERS.search(line)
            if not hit or is_comment(line):
                continue
            if is_python and hit.group().startswith("DP-"):
                continue        # an example in a description; the programs ask Sway for the screens
            if hit.group() in PERSONAL_APPS and path.suffix != ".toml":
                continue        # an example in the guide; only the settings files act on a name
            out.append(f"{path.relative_to(share)}:{n}: {line.strip()[:120]}")
    return out


def copy(share: Path) -> None:
    for folder in FOLDERS:
        shutil.copytree(REPO / folder, share / folder, ignore=SKIP)
    for name in FILES:
        (share / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / name, share / name)


def rewrite(share: Path) -> None:
    for path in (p for p in share.rglob("*") if p.is_file()):
        text = text_of(path)
        if text and REPO_PATHS.search(text):
            path.write_text(REPO_PATHS.sub(SHARE, text), encoding="utf-8")

    sway = share / "sway/config"
    change(sway, r"^output DP-\d mode .*\n", "", 3)
    change(sway, r"^include ~/\.config/sway/outputs$",
           "# (the screens' own lines are in ~/.config/sway/outputs, read by ~/.config/sway/config)")
    change(sway, r"^input type:keyboard \{\n(?: +xkb_\w+ .*\n)+\}$",
           "# (the keyboard's own lines are in ~/.config/sway/config)")
    change(sway, r"^exec sh -c 'if command -v nightforge .*wlsunset -l .*$",
           "exec sh -c 'command -v nightforge >/dev/null && exec nightforge start'")

    settings = share / "applets/settings/settings.toml"
    change(settings, r'^command = "python3 ~/Programs/forge-suite/(\w+)/main\.py".*$', r'command = "\1"', 5)
    for name in ("applets/nightlight/hypeforge-nightlight", "applets/panels/views/quick.py"):
        change(share / name, r', Path\.home\(\) / "Programs/forge-suite/nightforge"\]', "]")

    for name in ("placement", "workspaces"):
        change(share / f"applets/{name}/{name}.toml", r"^screens = \[.*\]$", "screens = []")
    change(share / "applets/workspaces/workspaces.toml", r'^"DP-\d" = \[\]\n', "", 3)
    for name, count in (("workspaces", 5), ("sections", 3)):
        path = share / f"applets/{name}/{name}.toml"
        apps = "|".join(re.escape(a) for a in PERSONAL_APPS)
        if name == "workspaces":
            change(path, rf'^  "(?:{apps})",\n', "", count)
        else:
            change(path, rf'^apps = \["(?:{apps})"\].*\n', "", count)


def entries(root: Path, share: Path) -> None:
    system = root / "usr/share/applications"
    system.mkdir(parents=True)
    (share / "applications").mkdir()
    for name in OWN_ENTRIES + HOME_ENTRIES:
        text = REPO_PATHS.sub(SHARE, (REPO / f"applications/{name}.desktop").read_text(encoding="utf-8"))
        text = re.sub(r"python3 /home/jetomev/Programs/forge-suite/(\w+)/main\.py", r"\1", text)
        if name in ("displayforge", "nightforge"):
            text, n = re.subn(r"^TryExec=alacritty$", f"TryExec={name}", text, flags=re.M)
            if n != 1:
                raise StageError(f"{name}.desktop: its TryExec line moved")
        if name in OWN_ENTRIES:
            (system / f"{name}.desktop").write_text(text, encoding="utf-8")
        else:
            (share / f"applications/{name}.desktop").write_text(text, encoding="utf-8")

    logins = root / "usr/share/wayland-sessions"
    logins.mkdir(parents=True)
    session = f"{SHARE}/sway-hypeforge/hypeforge-session"
    for source, target, command in (("hypeforge.desktop", "sway-hypeforge.desktop", session),
                                    ("hypeforge-safe.desktop", "sway-hypeforge-safe.desktop", f"{session} --safe")):
        shutil.copy(REPO / "sway-hypeforge" / source, logins / target)
        change(logins / target, r"^Exec=.*$", f"Exec={command}")


def stage(root: Path) -> Path:
    share = root / SHARE.lstrip("/")
    if share.exists():
        raise StageError(f"{share} is there already")
    copy(share)
    rewrite(share)
    entries(root, share)
    links = root / "usr/bin"
    links.mkdir(parents=True, exist_ok=True)
    for name, target in COMMANDS.items():
        if not (share / target).is_file():
            raise StageError(f"{target} is gone, and {name} is called by name")
        (links / name).symlink_to(f"{SHARE}/{target}")
    left = leftovers(root / "usr/share")
    if left:
        raise StageError("these lines still speak of the test desktop:\n  " + "\n  ".join(left))
    return share


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        print(f"staged in {stage(Path(sys.argv[1]).resolve())}")
    except StageError as why:
        sys.exit(f"stage.py: {why}")
