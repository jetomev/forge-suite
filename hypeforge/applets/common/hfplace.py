"""hypeForge applets · Window Placement's fill order (D-47, D-50), shared.

Every screen is 2x2 (windowForge D-3, D-4, Javier 2026-12-08): the order names each window's screen and
quarter. A screen's first window takes the whole screen. The second splits it by where it goes: to a top
quarter left | right (the first moves to the other side), to a bottom one top / bottom (the first moves
up). Each later one takes its quarter and pushes the window covering it to the other half of its room.
The old names still read: fill = whole, right = top right, under-right = bottom right (the same places).

Window Placement uses it for every new window; the Workspaces applet uses it for a window it has
just taken to its own workspace (F-50, #55), so that window lands in the next free spot too.
Python standard library only.
"""

import os
import tomllib
from pathlib import Path

from hfapps import taken_over
from hfmode import mode
from hfsway import GET_TREE, GET_WORKSPACES, quoted

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "hypeforge/applets/placement.toml"
QUARTERS = {"top-left": (0, 0), "top-right": (0, 1), "bottom-left": (1, 0), "bottom-right": (1, 1)}
OLD_NAMES = {"fill": "whole", "right": "top-right", "under-right": "bottom-right"}
PER_SCREEN = 4
MARK = "_hypeforge_place"


def tidy(rows):
    """[(screen, spot)] as Placement uses it: old names read as quarters, a screen's first entry is its
    whole, and a row it could never use (a quarter twice on one screen, a fifth window) is dropped."""
    out, seen = [], {}
    for screen, spot in rows:
        spot = OLD_NAMES.get(spot, spot)
        if spot != "whole" and spot not in QUARTERS:
            continue
        mine = seen.setdefault(screen, [])
        if not mine:
            spot = "whole"
        elif spot == "whole" or spot in mine or len(mine) >= PER_SCREEN:
            continue
        mine.append(spot)
        out.append((screen, spot))
    return out


def load():
    with open(CONFIG, "rb") as f:
        cfg = tomllib.load(f)
    rows = []
    for o in cfg.get("order", []):
        try:
            rows.append((int(o["screen"]) - 1, str(o["spot"])))
        except (KeyError, TypeError, ValueError):
            continue
    return bool(cfg.get("enabled", False)), list(cfg.get("screens", [])), tidy(rows)


# ---- Reading Sway's tree ---------------------------------------------------------------------

def find(node, test):
    if test(node):
        return node
    for child in node.get("nodes", []) + node.get("floating_nodes", []):
        hit = find(child, test)
        if hit:
            return hit
    return None


def leaves(node, skip=None):
    """The tiled windows inside `node`, left to right / top to bottom (floating ones not)."""
    if not node.get("nodes") and node.get("type") == "con":
        return [] if node["id"] == skip else [node]
    return [w for child in node.get("nodes", []) for w in leaves(child, skip)]


def kids(node, skip):
    return [k for k in node.get("nodes", []) if leaves(k, skip)]


def rooms(node, skip, rect=(0.0, 0.0, 1.0, 1.0), out=None):
    """Who covers what on a workspace, by its shape alone (every split in halves, as the rule makes
    them; the new window and its pull on the sizes left out): [(node, (x, y, w, h))], 0..1 each way.
    A tabbed or stacked group counts as one room."""
    out = [] if out is None else out
    ks = kids(node, skip)
    if not ks or node.get("layout") in ("tabbed", "stacked") and node.get("type") != "workspace":
        out.append((node, rect))
        return out
    if len(ks) == 1:
        return rooms(ks[0], skip, rect, out)
    x, y, w, h = rect
    across = node.get("layout", "splith") != "splitv"
    for i, k in enumerate(ks):
        part = (x + w * i / len(ks), y, w / len(ks), h) if across else (x, y + h * i / len(ks), w, h / len(ks))
        rooms(k, skip, part, out)
    return out


def covers(rect):
    x, y, w, h = rect
    return [q for q, (r, c) in QUARTERS.items() if x <= c / 2 + .25 < x + w and y <= r / 2 + .25 < y + h]


def leftover(order, screen):
    """The quarter a screen's first window ends in: the one no other entry of that screen names."""
    named = [q for s, q in order if s == screen and q in QUARTERS]
    return next((q for q in QUARTERS if q not in named), "bottom-right")


def room_of(workspace, quarter, skip):
    return next(((n, covers(r)) for n, r in rooms(workspace, skip) if quarter in covers(r)), (None, []))


# ---- Placing ---------------------------------------------------------------------------------

def place(sway, screens, order, new_id, handed_over=False, row=None, focus=True):
    """Put window `new_id` in the next free spot. `handed_over`: the Workspaces applet calls this
    for a window it has taken to its workspace; Placement's own watcher leaves those alone.
    `row`: {screen: workspace name} — place it inside THAT workspace (one cell per screen), on
    screen or not, instead of what is on screen now; D-98: a window sent with Win + Shift + N
    lands in the next free spot there, like a window that opens there. `focus=False` keeps the
    keyboard where it is (a focus would drag a screen to the unseen workspace)."""
    if mode() == "floating":  # the window mode floats it instead (D-130); Placement steps aside
        return
    tree = sway.ask(GET_TREE)
    new = find(tree, lambda n: n.get("id") == new_id)
    if not new or new.get("type") != "con":  # floating windows are "floating_con"
        return
    if taken_over(new) and not handed_over:  # the Workspaces applet is placing it (F-50)
        return
    if row is None:
        shown = {ws["output"]: ws["name"] for ws in sway.ask(GET_WORKSPACES) if ws["visible"]}
        home = find(tree, lambda n: n.get("type") == "workspace" and find(n, lambda m: m.get("id") == new_id))
        if not home or home["name"] not in shown.values():
            return  # it opened somewhere not on screen (sent there on purpose): leave it
        names = [shown.get(s) for s in screens]
    else:
        names = [row.get(s) for s in screens]
    workspaces = [find(tree, lambda n, name=name: n.get("type") == "workspace" and n.get("name") == name)
                  or ({"name": name, "nodes": [], "floating_nodes": []} if name and row is not None else None)
                  for name in names]                    # a cell nothing ever opened on: Sway makes it on the move

    counts = [len(leaves(w, new_id)) if w else 0 for w in workspaces]
    order = tidy(order)
    # The next free spot: the first in the order whose screen has exactly the entries before it.
    before = {}
    for screen, spot in order:
        k = before.get(screen, 0)
        before[screen] = k + 1
        if screen < len(workspaces) and workspaces[screen] and counts[screen] == k:
            return put(sway, workspaces[screen], screen, spot, new_id, tab=False, focus=focus)
    # Every spot taken: round the order again, as tabs.
    total = sum(counts)
    screen, spot = order[(total - len(order)) % len(order)] if total >= len(order) else order[0]
    if screen < len(workspaces) and workspaces[screen]:
        if spot == "whole":
            spot = leftover(order, screen)
        put(sway, workspaces[screen], screen, spot, new_id, tab=True, focus=focus)


def put(sway, workspace, screen, spot, new_id, tab, focus=True):
    me = f"[con_id={new_id}]"
    after = [f"{me} focus"] if focus else []
    if not tab and spot == "whole":
        sway.run(f"{me} move container to workspace {quoted(workspace['name'])}", *after)
        return
    target, quarters = room_of(workspace, spot, new_id)
    if not target:
        return
    r, c = QUARTERS[spot]
    last = []
    if tab or len(quarters) == 1:          # every quarter taken (or this one already alone): a tab
        if target.get("layout") in ("tabbed", "stacked") and target.get("nodes"):
            anchor = target["nodes"][-1]["id"]          # join the tabs, as the last one
            prepare = []
        else:
            anchor = (leaves(target, new_id) or [target])[0]["id"]
            prepare = [f"[con_id={anchor}] split v", f"[con_id={anchor}] layout tabbed"]
    else:
        rows = {QUARTERS[q][0] for q in quarters}
        anchor = target["id"]
        if len(quarters) == 4:             # the second window: the row it goes to decides
            way, first = ("h", c == 0) if r == 0 else ("v", False)
        elif len(rows) == 1:               # a room across: split it left | right
            way, first = "h", c == 0
        else:                              # a room down: split it top / bottom
            way, first = "v", r == 0
        prepare = [f"[con_id={anchor}] split {way}"]
        if first:
            last = [f"{me} move {'left' if way == 'h' else 'up'}"]
    sway.run(*prepare,
             f"[con_id={anchor}] mark --add {MARK}",
             f"{me} move container to mark {MARK}",
             f"[con_id={anchor}] unmark {MARK}",
             *last, *after)
