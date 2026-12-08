#!/usr/bin/env python3
"""Builds windowForge's design drawings: every terminal drawing exactly 100 columns, checked.

Same builder as displayForge's, workspaceForge's and nightForge's: {style:text} marks a coloured run.
The values are Javier's real ones on 2026-12-08: floating mode on, the first window 16 px from the
top-left of the free room and each next one 32 px down and right, Win + arrows snapping, tuck-away on;
Window Placement on, screens DP-3 (middle) · DP-2 (left) · DP-1 (right), his fill order of 10-07.
"""
import html, re, sys

W = 100
TOK = re.compile(r"\{([a-z0-9 ]+):((?:[^{}]|\{\})*?)\}")


def vis(s):
    return TOK.sub(lambda m: m.group(2), s)


def render(s):
    out, pos = [], 0
    for m in TOK.finditer(s):
        out.append(html.escape(s[pos:m.start()]))
        out.append(f'<span class="{m.group(1)}">{html.escape(m.group(2))}</span>')
        pos = m.end()
    out.append(html.escape(s[pos:]))
    return "".join(out)


def line(s, cls=None):
    n = len(vis(s))
    if n > W:
        sys.exit(f"TOO WIDE ({n}): {vis(s)!r}")
    body = render(s) + " " * (W - n)
    return f'<span class="{cls}">{body}</span>' if cls else body


def header(active, right="KognogOS · javier · nothing changed yet"):
    left = " {v b:windowForge 0.1.0}{m: · how windows open and where they go}"
    gap = W - len(vis(left)) - len(right) - 1
    top = line(left + " " * gap + "{m:" + right + "} ", "hdr")
    items = [("Mode", "M"), ("Floating", "F"), ("Tiling", "T"), ("Help ▾", "H"), ("Quit", "Q")]
    parts = []
    for name, letter in items:
        if name.startswith(active):
            parts.append("{act: " + name + " }")
        else:
            i = name.index(letter)
            parts.append(name[:i] + "{u:" + letter + "}" + name[i + 1:])
    return [top, line(" " + "   ".join(parts), "bar")]


def hint(s):
    return line(" " + s, "hdr")


def term(lines, cls="term"):
    return f'<div class="{cls}"><pre>' + "\n".join(lines) + "</pre></div>"


def box(title, rows, width, cls="a"):
    t = f"╭─ {title} " if title else "╭"
    out = ["{" + cls + ":" + t + "─" * (width - len(t) - 1) + "╮}"]
    for r in rows:
        pad_ = width - 4 - len(vis(r))
        if pad_ < 0:
            sys.exit(f"BOX ROW TOO WIDE: {vis(r)!r}")
        out.append("{" + cls + ":│} " + r + " " * pad_ + " {" + cls + ":│}")
    out.append("{" + cls + ":╰" + "─" * (width - 2) + "╯}")
    return out


def pad(lines, total=30):
    if len(lines) > total:
        sys.exit(f"TOO TALL ({len(lines)} lines)")
    return lines[:-1] + [blank] * (total - len(lines)) + lines[-1:]


blank = line("")


def toggle(on):
    return "{ok b:● On }" if on else "{m:○ Off}"


def choice(options, pick):
    return "   ".join("{act: (•) " + o + " }" if o == pick else "( ) " + o for o in options)


# ---- 1 · Mode -----------------------------------------------------------------------------------------

def s_mode():
    L = header("Mode")
    L += [blank]
    L += [line("  " + r) for r in box("Right now", [
        "{ok b:● Floating windows}   {m:new windows open on their own, near the top-left, each a step}",
        "{m:                       down and right of the last; drag them where you like}"], 96, "ok")]
    L += [blank,
          line("  {b:How windows open}   " + choice(["Floating Windows", "Tiling Windows"], "Floating Windows")),
          blank,
          line("  {b:Floating}           {m:each window on its own, above the others, any size, anywhere}"),
          line("                     {d:its options: the Floating page (f)}"),
          line("  {b:Tiling}             {m:each window takes the next free spot of the grid, in your order}"),
          line("                     {d:its options and the order: the Tiling page (t)}"),
          blank]
    L += [line("  " + r) for r in box("When you switch", [
        "{b:It happens at once}, like the bar's button, and stays after a restart.",
        "{m:To floating:} each window in the grid floats where it is, at its size.",
        "{m:To tiling:}   the windows that floating mode floated go back into the grid; dialogs,",
        "             small tools and the ones you floated by hand stay floating.",
        "{d:The same switch as the bar's button (󰖲, in the volume · network group): change one,}",
        "{d:the other follows.}"], 96)]
    L += [blank, hint("{a:← →} {d:choose}  ·  {a:f} {d:Floating}  ·  {a:t} {d:Tiling}  ·  {a:F1} {d:help}  ·  {a:q} {d:quit}")]
    return pad(L)


# ---- 2 · Floating -----------------------------------------------------------------------------------

def s_floating():
    L = header("Floating")
    L += [blank,
          line("  {b:Step to the next one}   " + choice(["Small", "Medium", "Large"], "Medium") +
               "   {d:24 · 32 · 48 px}"),
          line("                         {d:each new window opens this far down and to the right of the last}"),
          blank,
          line("  {b:Win + arrows snap}      " + toggle(True) + "   {d:Win + ← → ↑ ↓ puts the window on that half of its screen}"),
          line("                                    {d:Off: those keys are free for something else}"),
          blank]
    L += [line("  " + r) for r in box("Always on", [
        "{m:New windows:} open near the top-left, on top of the others.",
        "{m:A click on a window:} brings it to the front; the others go behind it. Nothing is minimised.",
        "{m:Our title bar:} drag to move · right click = the window menu.",
        "{m:Win + Shift + Space:} floats or un-floats one window by hand, in either mode."], 96)]
    L += [blank, hint("{a:↑ ↓} {d:pick}  ·  {a:← →} {d:choose}  ·  {a:o} {d:on/off}  ·  {a:m t} {d:other pages}  ·  {a:F1} {d:help}")]
    return pad(L)


# ---- 3 · Tiling: 2x2 on every screen, the order set freely (D-3) ------------------------------------

NAMES = {1: "Middle", 2: "Left", 3: "Right"}
Q = {"TL": (0, 0), "TR": (0, 1), "BL": (1, 0), "BR": (1, 1)}
QWORDS = {"TL": "top left", "TR": "top right", "BL": "bottom left", "BR": "bottom right", None: "whole screen"}
# Javier's order of 10-07 in quarters: the same places as today (right half = top right, then bottom right)
ORDER = [(1, None), (2, None), (3, None), (2, "TR"), (3, "TR"), (2, "BR"), (3, "BR"), (1, "TR"), (1, "BR")]


def fill(order, screen):
    """Javier's rule (D-3): alone = whole screen; the 2nd to a top quarter splits the screen left|right
    (the first moves to the other side), to a bottom quarter splits it top/bottom (the first moves up);
    after that each new one takes its quarter and pushes the window that covered it to the other half
    of that window's room. Returns {(row, col): window number}."""
    own = {}
    for n, (s, q) in enumerate(order, 1):
        if s != screen:
            continue
        if not own:
            own = {c: n for c in Q.values()}
            continue
        r, c = Q[q]
        old = own[(r, c)]
        cells = [k for k, v in own.items() if v == old]
        if len(cells) == 4:          # the second window: split by the row it goes to
            keep = [(r, 1 - c), (1 - r, 1 - c)] if r == 0 else [(0, 0), (0, 1)]
            mine = [(1 - r, c), (r, c)] if r == 0 else [(1, 0), (1, 1)]
        else:                        # later: split the room it lands in
            mine = [(r, c)]
            keep = [k for k in cells if k != (r, c)]
        for k in mine:
            own[k] = n
        for k in keep:
            own[k] = old
    return own


def monitor(own, w=18, hi=()):
    """A screen drawn w × 7 from {(row, col): window}; window numbers in `hi` in green."""
    H, lw = 7, w // 2 - 1
    g = [[" "] * w for _ in range(H)]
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
    if border[2][lw] or border[4][lw]:
        border[3][lw] = True
    if o(0, 0) != o(1, 0):
        for x in range(0, lw + 1):
            border[3][x] = True
    if o(0, 1) != o(1, 1):
        for x in range(lw, w):
            border[3][x] = True
    if not (border[2][lw] or border[4][lw]) and border[3][lw - 1] != border[3][lw + 1]:
        border[3][lw] = border[3][lw - 1] and border[3][lw + 1]
    CH = {(0, 1, 0, 1): "─", (1, 0, 1, 0): "│", (0, 1, 1, 0): "┌", (0, 0, 1, 1): "┐", (1, 1, 0, 0): "└",
          (1, 0, 0, 1): "┘", (1, 1, 1, 0): "├", (1, 0, 1, 1): "┤", (0, 1, 1, 1): "┬", (1, 1, 0, 1): "┴",
          (1, 1, 1, 1): "┼", (0, 1, 0, 0): "─", (0, 0, 0, 1): "─", (1, 0, 0, 0): "│", (0, 0, 1, 0): "│"}
    for y in range(H):
        for x in range(w):
            if border[y][x]:
                up = y > 0 and border[y - 1][x]
                rt = x < w - 1 and border[y][x + 1]
                dn = y < H - 1 and border[y + 1][x]
                lf = x > 0 and border[y][x - 1]
                g[y][x] = CH.get((int(up), int(rt), int(dn), int(lf)), "·")
    labels = {}
    for n in set(own.values()):
        cells = [k for k, v in own.items() if v == n]
        rows = {k[0] for k in cells}
        cols = {k[1] for k in cells}
        y = 3 if len(rows) == 2 else (2 if 0 in rows else 4)
        x0, x1 = (1, w - 1) if len(cols) == 2 else ((1, lw) if 0 in cols else (lw + 1, w - 1))
        t = str(n)
        x = x0 + (x1 - x0 - len(t)) // 2
        labels[(y, x)] = t
    if not own:
        labels[(3, w // 2 - 1)] = "·"
    out = []
    for y in range(H):
        row, x = "", 0
        while x < w:
            if (y, x) in labels:
                t = labels[(y, x)]
                st = "ok b" if t in hi else ("d" if t == "·" else "v b")
                row += "{" + st + ":" + t + "}"
                x += len(t)
            else:
                j = x
                while j < w and (y, j) not in labels:
                    j += 1
                seg = "".join(g[y][x:j])
                row += "{d:" + seg + "}" if seg.strip() else seg
                x = j
        out.append(row)
    return out


def three(order, w=18, gap="  ", hi=()):
    m = [monitor(fill(order, k), w, hi) for k in (2, 1, 3)]
    return [gap.join(r[i] for r in m) for i in range(7)]


def screens_picture(order):
    return (["{m:   Left · DP-2         Middle · DP-3       Right · DP-1}",
             "{d:   screen 2            screen 1            screen 3}"] +
            ["  " + r for r in three(order)])


def s_tiling():
    L = header("Tiling")
    L += [blank,
          line("  {b:Window Placement}  " + toggle(True) + "   {d:Off: Sway's own way (each new window splits the one in focus)}"),
          line("  {b:Your screens}      {fld: 1 · Middle · DP-3 }  {fld: 2 · Left · DP-2 }  {fld: 3 · Right · DP-1 }   {btn: Change (s) }"),
          blank]
    rows = ["{m:    #   Screen   Quarter}"]
    for i, (s, q) in enumerate(ORDER, 1):
        txt = f" {i:>3}   {NAMES[s]:<7}  {QWORDS[q]:<13} "
        rows.append("{sel:" + txt + "}" if i == 4 else txt)
    pic = screens_picture(ORDER)
    for i in range(max(len(rows), len(pic))):
        a = rows[i] if i < len(rows) else ""
        b = pic[i] if i < len(pic) else ""
        L.append(line(" " + a + " " * (32 - len(vis(a))) + "{d:│} " + b))
    L += [line("  {btn: Move Up (+) } {btn: Move Down (-) } {btn: Add (a) } {btn: Remove (d) } {btn: Back to my saved order (r) }")]
    L += [blank,
          line("  {d:Every screen is 2x2. Pick each window's screen and quarter, in any order; up to four per screen.}"),
          line("  {d:A screen's first window takes the whole screen; the next ones split it (see How a screen fills).}"),
          line("  {d:Once every quarter is taken, new windows stack as tabs, round the same order.}")]
    L += [blank, hint("{a:↑ ↓} {d:pick}  ·  {a:← →} {d:screen}  ·  {a:Space} {d:quarter}  ·  {a:+ -} {d:move}  ·  {a:a d} {d:add/remove}  ·  {a:F10} {d:save}")]
    return pad(L)


def s_fill():
    """Not a screen of the app: Javier's rule (D-3) drawn step by step, one screen, two ways."""
    def strip(order, title):
        steps = [order[:k] for k in range(1, 5)]
        mons = [monitor(fill(st, 1), 18, hi=(str(len(st)),)) for st in steps]
        heads = []
        for k, st in enumerate(steps, 1):
            q = st[-1][1]
            heads.append(f"{k} · " + ("alone" if q is None else QWORDS[q]))
        out = [line("  {b:" + title + "}"),
               line("  " + "    ".join("{m:" + h.ljust(18) + "}" for h in heads))]
        for i in range(7):
            arrow = " →  " if i == 3 else "    "
            out.append(line("  " + ("{d:" + arrow + "}").join(m[i] for m in mons)))
        return out
    L = [blank]
    L += strip([(1, None), (1, "TL"), (1, "BL"), (1, "TR")],
               "The second window goes to a top quarter: the screen splits left | right")
    L += [line("  {d:Window 2 takes the left side, top to bottom, and pushes window 1 to the right. Window 3 splits}"),
          line("  {d:the left side; window 4 splits the right, and window 1 ends in the quarter left over.}"), blank]
    L += strip([(1, None), (1, "BR"), (1, "BL"), (1, "TR")],
               "The second window goes to a bottom quarter: the screen splits top / bottom")
    L += [line("  {d:Window 2 takes the bottom, left to right, and pushes window 1 up. Window 3 splits the bottom;}"),
          line("  {d:window 4 splits the top. The newest window is green.}"), blank]
    return L


# ---- Save: a pop-up review with the screens before and after, then a backup, then Placement reloads --

NOW = ORDER + [(1, "BL")]


def s_save():
    L = header("Tiling", right="KognogOS · javier · the order changed")
    L += [blank] * 2
    before, now = three(ORDER, 14, " "), three(NOW, 14, " ", hi=("10",))
    rows = ["",
            "{m:Before}" + " " * 39 + "{m:Now}",
            "{d:Left          Middle        Right}" + " " * 11 + "{d:Left          Middle        Right}"]
    rows += [before[i] + "    " + now[i] for i in range(7)]
    rows += ["",
             "{ok:You added window 10:} Middle, bottom left. It splits window 1's side.",
             "A backup of the old order is kept; the next window you open follows the new one.",
             "Open windows stay where they are.",
             "",
             "                         {pri: Save (Enter) }    {btn: Cancel (Esc) }",
             ""]
    L += [line("  " + r) for r in box("Save the tiling order?", rows, 96, "a")]
    L += [hint("{a:Enter} {d:save}  ·  {a:Esc} {d:cancel: nothing is written}")]
    return pad(L)


SCREENS = {"mode": s_mode(), "floating": s_floating(), "tiling": s_tiling(), "save": s_save(), "fill": s_fill()}

if __name__ == "__main__":
    for k, v in SCREENS.items():
        print(k, len(v), "lines")
