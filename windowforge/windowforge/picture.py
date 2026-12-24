"""The screens drawn in characters: where each window of the fill order lands (D-3, D-4).

Javier's rule (D-4), the same one hypeForge's Window Placement follows (hfplace): alone = the whole screen;
the second to a top quarter splits the screen left | right (the first moves to the other side), to a
bottom one top / bottom (the first moves up); each later one takes its quarter and pushes the window
covering it to the other half of its room.
"""

from __future__ import annotations

from .settings import PER_SCREEN, QUARTERS, SPOT_WORDS, WHOLE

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


def _frame(own: dict, w: int, h: int) -> list[list[str]]:
    """The empty screen, w × h characters, with a line between windows that differ."""
    mid, lw = h // 2, w // 2 - 1
    border = [[False] * w for _ in range(h)]
    for x in range(w):
        border[0][x] = border[h - 1][x] = True
    for y in range(h):
        border[y][0] = border[y][w - 1] = True
    o = lambda r, c: own.get((r, c))
    if o(0, 0) != o(0, 1):
        for y in range(1, mid):
            border[y][lw] = True
    if o(1, 0) != o(1, 1):
        for y in range(mid + 1, h - 1):
            border[y][lw] = True
    if o(0, 0) != o(1, 0):
        for x in range(0, lw + 1):
            border[mid][x] = True
    if o(0, 1) != o(1, 1):
        for x in range(lw, w):
            border[mid][x] = True
    border[mid][lw] = border[mid - 1][lw] or border[mid + 1][lw] or (border[mid][lw - 1] and border[mid][lw + 1])
    g = [[" "] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if border[y][x]:
                key = (int(y > 0 and border[y - 1][x]), int(x < w - 1 and border[y][x + 1]),
                       int(y < h - 1 and border[y + 1][x]), int(x > 0 and border[y][x - 1]))
                g[y][x] = _CH.get(key, "·")
    return g


def free_spots(order: list[tuple[int, str]], screen: int) -> list[tuple[str, str]]:
    """[(button words, spot)] where the next window can really go on a screen (D-9): only spots Window
    Placement follows. Empty when the screen has its four windows."""
    mine = [spot for s, spot in order if s == screen]
    if not mine:
        return [("Whole screen", WHOLE)]
    if len(mine) == 1:                   # a top quarter gives that whole side, a bottom one the whole bottom
        return [("Left", "top-left"), ("Right", "top-right"), ("Below", "bottom-right")]
    own = fill(order, screen)
    seen = list(own.values())
    return [(SPOT_WORDS[q].capitalize(), q) for q in QUARTERS
            if q not in mine and seen.count(own[CELL[q]]) > 1] if len(mine) < PER_SCREEN else []


def spot_at(spots: list[tuple[str, str]], x: float, y: float) -> int | None:
    """Which of `free_spots` is under the pointer; x and y go 0..1 over the drawing."""
    names = [spot for _words, spot in spots]
    if names == [WHOLE]:
        return 0
    if [words for words, _spot in spots] == ["Left", "Right", "Below"]:
        return 2 if y >= .7 else int(x >= .5)
    here = next(q for q, cell in CELL.items() if cell == (int(y >= .5), int(x >= .5)))
    return names.index(here) if here in names else None


def drawing(own: dict, w: int, h: int, new: int | None = None) -> str:
    """One big screen with the words in it: Window 1, Window 2… and `new` as "+ Window 3 / here"."""
    g = _frame(own, w, h)
    mid, lw = h // 2, w // 2 - 1
    style = {}
    for n in set(own.values()):
        cells = [k for k, v in own.items() if v == n]
        rows, cols = {k[0] for k in cells}, {k[1] for k in cells}
        y0, y1 = (1, h - 1) if len(rows) == 2 else ((1, mid) if 0 in rows else (mid + 1, h - 1))
        x0, x1 = (1, w - 1) if len(cols) == 2 else ((1, lw) if 0 in cols else (lw + 1, w - 1))
        text = [f"+ Window {n}", "here"] if n == new else [f"Window {n}"]
        if n == new:
            for y in range(y0, y1):
                for x in range(x0, x1):
                    style[(y, x)] = "$forge-ok"
        top = y0 + (y1 - y0 - len(text)) // 2
        for i, t in enumerate(text):
            left = x0 + max(0, (x1 - x0 - len(t)) // 2)
            for j, ch in enumerate(t[:x1 - x0]):
                g[top + i][left + j] = ch
                style[(top + i, left + j)] = "$forge-ok b" if n == new else "b"
    out = []
    for y in range(h):
        row, x = "", 0
        while x < w:
            st, j = style.get((y, x), "$forge-muted"), x
            while j < w and style.get((y, j), "$forge-muted") == st:
                j += 1
            row += f"[{st}]{''.join(g[y][x:j])}[/]"
            x = j
        out.append(row)
    return "\n".join(out)


def monitor(own: dict, w: int = 18, mark: set[int] = frozenset()) -> list[str]:
    """One screen, w × 7, as Rich markup. `mark`: window numbers in green (changed)."""
    H, lw = 7, w // 2 - 1
    g = _frame(own, w, H)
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
                style = "$forge-ok b" if n in mark else "b"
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


def screens(order, screen_names: list[str], w: int = 18, gap: str = "  ", mark=frozenset(),
            heads: bool = True) -> str:
    """Every screen side by side, as they sit on the desk, with a title line over each."""
    count = len(screen_names) or 3
    left_to_right = sides(order, count)
    mons = [monitor(fill(order, s), w, set(mark)) for s in left_to_right]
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
