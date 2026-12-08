"""The screens drawn in characters: where each window of the fill order lands (D-3, D-4).

Javier's rule (D-4), the same one hypeForge's Window Placement follows (hfplace): alone = the whole screen;
the second to a top quarter splits the screen left | right (the first moves to the other side), to a
bottom one top / bottom (the first moves up); each later one takes its quarter and pushes the window
covering it to the other half of its room.
"""

from __future__ import annotations

from .settings import QUARTERS, WHOLE

CELL = {"top-left": (0, 0), "top-right": (0, 1), "bottom-left": (1, 0), "bottom-right": (1, 1)}
assert set(CELL) == set(QUARTERS)


def fill(order: list[tuple[int, str]], screen: int) -> dict[tuple[int, int], int]:
    """{(row, col): window number} on one screen once every window of the order is open."""
    own: dict[tuple[int, int], int] = {}
    for n, (s, q) in enumerate(order, 1):
        if s != screen:
            continue
        if not own or q == WHOLE:
            own = {c: n for c in CELL.values()} if not own else own
            continue
        r, c = CELL[q]
        old = own[(r, c)]
        cells = [k for k, v in own.items() if v == old]
        if len(cells) == 4:
            keep = [(0, 1 - c), (1, 1 - c)] if r == 0 else [(0, 0), (0, 1)]
            mine = [(0, c), (1, c)] if r == 0 else [(1, 0), (1, 1)]
        elif len(cells) == 1:
            continue                     # already alone there: Placement makes it a tab
        else:
            mine = [(r, c)]
            keep = [k for k in cells if k != (r, c)]
        for k in mine:
            own[k] = n
        for k in keep:
            own[k] = old
    return own


_CH = {(0, 1, 0, 1): "─", (1, 0, 1, 0): "│", (0, 1, 1, 0): "┌", (0, 0, 1, 1): "┐", (1, 1, 0, 0): "└",
       (1, 0, 0, 1): "┘", (1, 1, 1, 0): "├", (1, 0, 1, 1): "┤", (0, 1, 1, 1): "┬", (1, 1, 0, 1): "┴",
       (1, 1, 1, 1): "┼", (0, 1, 0, 0): "─", (0, 0, 0, 1): "─", (1, 0, 0, 0): "│", (0, 0, 1, 0): "│"}


def monitor(own: dict, w: int = 18, mark: set[int] = frozenset(), pick: int | None = None) -> list[str]:
    """One screen, w × 7, as Rich markup. `mark`: window numbers in green (changed); `pick`: the one
    selected in the list, in the accent colour."""
    H, lw = 7, w // 2 - 1
    border = [[False] * w for _ in range(H)]
    for x in range(w):
        border[0][x] = border[H - 1][x] = True
    for y in range(H):
        border[y][0] = border[y][w - 1] = True
    o = lambda r, c: own.get((r, c))
    if o(0, 0) != o(0, 1):
        border[1][lw] = border[2][lw] = True
    if o(1, 0) != o(1, 1):
        border[4][lw] = border[5][lw] = True
    if o(0, 0) != o(1, 0):
        for x in range(0, lw + 1):
            border[3][x] = True
    if o(0, 1) != o(1, 1):
        for x in range(lw, w):
            border[3][x] = True
    border[3][lw] = border[2][lw] or border[4][lw] or (border[3][lw - 1] and border[3][lw + 1])
    g = [[" "] * w for _ in range(H)]
    for y in range(H):
        for x in range(w):
            if border[y][x]:
                key = (int(y > 0 and border[y - 1][x]), int(x < w - 1 and border[y][x + 1]),
                       int(y < H - 1 and border[y + 1][x]), int(x > 0 and border[y][x - 1]))
                g[y][x] = _CH.get(key, "·")
    labels: dict[tuple[int, int], int | None] = {}
    for n in set(own.values()):
        cells = [k for k, v in own.items() if v == n]
        rows, cols = {k[0] for k in cells}, {k[1] for k in cells}
        y = 3 if len(rows) == 2 else (2 if 0 in rows else 4)
        x0, x1 = (1, w - 1) if len(cols) == 2 else ((1, lw) if 0 in cols else (lw + 1, w - 1))
        labels[(y, x0 + (x1 - x0 - len(str(n))) // 2)] = n
    if not own:
        labels[(3, w // 2 - 1)] = None
    out = []
    for y in range(H):
        row, x = "", 0
        while x < w:
            if (y, x) in labels:
                n = labels[(y, x)]
                if n is None:
                    row += "[$forge-muted]·[/]"
                    x += 1
                    continue
                style = "$forge-accent b reverse" if n == pick else ("$forge-ok b" if n in mark else "b")
                row += f"[{style}]{n}[/]"
                x += len(str(n))
            else:
                j = x
                while j < w and (y, j) not in labels:
                    j += 1
                seg = "".join(g[y][x:j])
                row += f"[$forge-muted]{seg}[/]" if seg.strip() else seg
                x = j
        out.append(row)
    return out


NICK = {1: "Middle", 2: "Left", 3: "Right"}     # three screens: the main one in the middle (Javier's desk)


def nickname(s: int, count: int) -> str:
    return NICK[s] if count == 3 else f"Screen {s}"


def sides(order, count: int) -> list[int]:
    """The screens left to right: 2, 1, 3 when there are three (the main one in the middle), else 1, 2…"""
    n = max(count, max((s for s, _ in order), default=1))
    return [2, 1, 3] if n == 3 else list(range(1, n + 1))


def screens(order, screen_names: list[str], w: int = 18, gap: str = "  ", mark=frozenset(), pick=None,
            heads: bool = True) -> str:
    """Every screen side by side, as they sit on the desk, with a title line over each."""
    count = len(screen_names) or 3
    left_to_right = sides(order, count)
    mons = [monitor(fill(order, s), w, set(mark), pick) for s in left_to_right]
    lines = []
    if heads:
        tops, subs = [], []
        for s in left_to_right:
            name = screen_names[s - 1] if s - 1 < len(screen_names) else "?"
            tops.append(f"{nickname(s, count)} · {name}"[:w].ljust(w))
            subs.append(f"screen {s}"[:w].ljust(w))
        lines += ["[$forge-muted]" + gap.join(tops) + "[/]", "[$forge-muted]" + gap.join(subs) + "[/]"]
    lines += [gap.join(m[i] for m in mons) for i in range(7)]
    return "\n".join(lines)
