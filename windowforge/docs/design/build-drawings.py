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
          line("  {b:Where new windows open}"),
          line("    {m:Top-left, under the bar}     {d:your pick, 12/08: the first 16 px in from the corner}"),
          line("    {b:Step to the next one}        " + choice(["Small", "Medium", "Large"], "Medium")),
          line("                                {d:24 · 32 (today) · 48 px down and to the right}"),
          blank,
          line("  {b:Win + arrows snap}           " + toggle(True) +
               "   {d:Win + ← → ↑ ↓ puts the window on that half}"),
          line("                                       {d:of its screen. Off: they move the focus}"),
          blank,
          line("  {b:Tuck away}                   " + toggle(True) +
               "   {d:click a window in the grid and the floating}"),
          line("                                       {d:ones covering it step aside (like minimised);}"),
          line("                                       {d:the taskbar or Win + − brings them back}"),
          blank]
    L += [line("  " + r) for r in box("Always on", [
        "{m:A program's own buttons:} Chrome's and Claude's minimise and maximise work (our Sway).",
        "{m:Our title bar:} drag to move · middle click tucks away · right click = the window menu.",
        "{m:Win + Shift + Space:} floats or un-floats one window by hand, in either mode."], 96)]
    L += [blank, hint("{a:↑ ↓} {d:pick}  ·  {a:← →} {d:choose}  ·  {a:o} {d:on/off}  ·  {a:m t} {d:other pages}  ·  {a:F1} {d:help}")]
    return pad(L)


# ---- 3 · Tiling: the screens and the fill order -----------------------------------------------------

NAMES = {1: "Middle", 2: "Left", 3: "Right"}
SPOT = ["whole screen", "right half", "bottom right"]
ORDER = [1, 2, 3, 2, 3, 2, 3, 1, 1]   # Javier's order, 10-07: the screens; the spot follows


def spots(order):
    seen, out = {}, []
    for s in order:
        k = seen.get(s, 0)
        seen[s] = k + 1
        out.append((s, SPOT[k]))
    return out


def monitor(screen, order, w=18):
    """One screen drawn 18 × 7: the numbers of the windows that land in each spot."""
    nums = {spot: str(i) for i, (s, spot) in enumerate(spots(order), 1) if s == screen}
    a, b, c = nums.get("whole screen", "·"), nums.get("right half", ""), nums.get("bottom right", "")
    lw = w // 2 - 1
    rw = w - lw - 3
    def cell(t, width):
        t = t.center(width)
        return t.replace(t.strip(), "{v b:" + t.strip() + "}") if t.strip() and t.strip() != "·" else t
    if not b:   # one window: the whole screen
        rows = ["┌" + "─" * (w - 2) + "┐"] + ["│" + " " * (w - 2) + "│"] * 2 + \
               ["│" + cell(a, w - 2) + "│"] + ["│" + " " * (w - 2) + "│"] * 2 + ["└" + "─" * (w - 2) + "┘"]
    else:
        top = cell(b, rw)
        bot = cell(c, rw) if c else " " * rw
        mid = "├" + "─" * rw + "┤" if c else "│" + " " * rw + "│"
        rows = ["┌" + "─" * lw + "┬" + "─" * rw + "┐",
                "│" + " " * lw + "│" + top + "│",
                "│" + " " * lw + mid,
                "│" + cell(a, lw) + "│" + " " * rw + "│",
                "│" + " " * lw + "│" + bot + "│",
                "│" + " " * lw + "│" + " " * rw + "│",
                "└" + "─" * lw + "┴" + "─" * rw + "┘"]
        rows[2] = "│" + " " * lw + mid
    return rows


def screens_picture(order):
    out = ["{m:   Left · DP-2         Middle · DP-3       Right · DP-1}",
           "{d:   screen 2            screen 1            screen 3}"]
    m = [monitor(2, order), monitor(1, order), monitor(3, order)]
    for i in range(7):
        out.append("  " + "  ".join("{d:" + r[i] + "}" if "{" not in r[i] else r[i] for r in (m[0], m[1], m[2])))
    return out


def s_tiling():
    L = header("Tiling")
    L += [blank,
          line("  {b:Window Placement}  " + toggle(True) + "   {d:Off: Sway's own way (each new window splits the one in focus)}"),
          line("  {b:Your screens}      {fld: 1 · Middle · DP-3 }  {fld: 2 · Left · DP-2 }  {fld: 3 · Right · DP-1 }   {btn: Change (s) }"),
          blank]
    rows = ["{m:    #   Screen    Spot}"]
    for i, (s, spot) in enumerate(spots(ORDER), 1):
        txt = f" {i:>3}   {NAMES[s]:<8}  {spot:<13}"
        rows.append("{sel:" + txt + "}" if i == 4 else txt)
    pic = screens_picture(ORDER)
    for i in range(max(len(rows), len(pic))):
        a = rows[i] if i < len(rows) else ""
        b = pic[i] if i < len(pic) else ""
        L.append(line(" " + a + " " * (32 - len(vis(a))) + "{d:│} " + b))
    L += [line("  {btn: Move Up (+) } {btn: Move Down (-) } {btn: Add (a) } {btn: Remove (d) } {btn: Your 10/07 Order (r) }")]
    L += [blank,
          line("  {d:You pick the screen; the spot follows by itself: a screen's first window takes the whole screen,}"),
          line("  {d:its second the right half, its third the bottom right. Once every spot is taken, new windows}"),
          line("  {d:stack as tabs, round the same order. A screen listed once is never split.}")]
    L += [blank, hint("{a:↑ ↓} {d:pick}  ·  {a:← →} {d:screen}  ·  {a:+ -} {d:move}  ·  {a:a d} {d:add/remove}  ·  {a:F10} {d:save}  ·  {a:F1} {d:help}")]
    return pad(L)


# ---- Save: a pop-up review, then a backup, then Placement reloads ------------------------------------

def s_save():
    L = header("Tiling", right="KognogOS · javier · the order changed")
    L += [blank] * 4
    L += [line("      " + r) for r in box("Save the tiling order?", [
        "",
        "{m:Window   1   2   3   4   5   6   7   8   9}",
        "{d:────────────────────────────────────────────────────────────────────────}",
        "Before   M   L   R   L   R   L   R   M   M     {d:M Middle · L Left · R Right}",
        "Now      M   L   R   {ok:M   L   R   L   R}   M     {d:you moved the Middle's}",
        "                                               {d:split up, from 8 to 4}",
        "",
        "{m:Written to}    ~/.config/hypeforge/applets/placement.toml",
        "{m:Backup first}  ~/.config/windowforge/backups/   {d:the last 20 are kept}",
        "{m:Then}          Window Placement reloads: the next window you open",
        "              follows the new order (open windows stay where they are)",
        "",
        "                  {pri: Save (Enter) }    {btn: Cancel (Esc) }",
        ""], 86, "a")]
    L += [blank] * 5
    L += [hint("{a:Enter} {d:save}  ·  {a:Esc} {d:cancel: nothing is written}")]
    return pad(L)


SCREENS = {"mode": s_mode(), "floating": s_floating(), "tiling": s_tiling(), "save": s_save()}

if __name__ == "__main__":
    for k, v in SCREENS.items():
        print(k, len(v), "lines")
