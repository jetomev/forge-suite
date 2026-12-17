"""windowForge — the app frame, on forgekit (the nightForge / workspaceForge pattern).

Design: docs/design/v0.1.0-screens.html, approved by Javier on 8 Dec 2026 (D-3 to D-5). Three pages.
The mode switch and the floating options act at once (like the bar's button); the tiling order waits
for Save, a pop-up with the screens before and after.
"""

from __future__ import annotations

import copy
import os

from rich.markup import escape
from textual import work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.message import Message
from textual.widgets import Button, Static

from forgekit import (
    FORGE_CSS, GPL3_NOTICE, MENU_HINT, Choices, ForgeApp, ForgeModal, SettingRow, Toggle, load_pages,
    start_check, sway_session,
)

from . import __version__
from .hype import Hands
from .picture import nickname, screens, sides
from .settings import (
    PER_SCREEN, QUARTERS, SPOT_WORDS, STEPS, WHOLE, Placement, Windows, changes, free_quarters, tidy_edit,
)

MANUAL_DIR = os.path.join(os.path.dirname(__file__), "manual")

WF_CSS = FORGE_CSS + """
.wf-box { height: auto; border: round $forge-border; border-title-color: $forge-accent; border-title-style: bold;
          padding: 0 1; margin: 1 1 1 0; }
#wf-now.-floating { border: round $forge-ok; border-title-color: $forge-ok; }
.wf-note { color: $forge-muted; height: auto; padding: 0 0 0 20; }
.wf-buttons { height: auto; padding: 0 0 0 1; }
.wf-buttons Button { margin: 0 1 0 0; min-width: 8; }
#wf-tiling-top { height: auto; }
#wf-order-row { height: auto; margin: 1 0 0 0; }
#wf-order { width: 34; height: auto; padding: 0 1; border: round $forge-border; }
#wf-order:focus { border: round $forge-accent; }
#wf-picture { width: 1fr; height: auto; padding: 0 0 0 2; }
#wf-screens-line { height: auto; padding: 0 0 0 1; }
#wf-screens-names { width: auto; padding: 1 0 0 0; }
#wf-problems { height: auto; color: $forge-warn; padding: 0 0 0 1; }
#wf-save-body { padding: 0; }
#wf-screens-body { height: auto; padding: 1 2; }
SaveDialog .forge-panel { width: 97; max-width: 100%; }
"""


def screen_words(s: int, names: list[str]) -> str:
    count = len(names) or 3
    nick = nickname(s, count)
    return nick if nick.startswith("Screen") else f"{nick}"


class Session:
    """The floating options and the mode act at once; the placement waits for Save."""

    def __init__(self, windows: Windows, placement: Placement) -> None:
        self.windows = windows
        self.saved = placement
        self.pending = copy.deepcopy(placement)

    def changes(self) -> list[tuple[str, str, str]]:
        s, p = self.saved, self.pending
        rows = []
        if s.enabled != p.enabled:
            rows.append(("Window Placement", "on" if s.enabled else "off", "on" if p.enabled else "off"))
        if s.screens != p.screens:
            rows.append(("Your screens", ", ".join(s.screens) or "none", ", ".join(p.screens) or "none"))
        names = p.screens
        for n in changes(s.order, p.order):
            def where(o):
                if n > len(o):
                    return "—"
                sc, spot = o[n - 1]
                return f"{screen_words(sc, names)}, {SPOT_WORDS[spot]}"
            rows.append((f"Window {n}", where(s.order), where(p.order)))
        return rows

    @property
    def change_count(self) -> int:
        return len(self.changes())


# ---- the pop-ups ------------------------------------------------------------------------------------

class SaveDialog(ForgeModal[bool]):
    """The review: the screens before and now, what changed in plain words (Javier's approved Save, D-5)."""

    BINDINGS = [Binding("escape", "cancel", "", show=False), Binding("enter", "save", "", show=False)]

    def __init__(self, session: Session) -> None:
        super().__init__()
        self.session = session

    def compose(self) -> ComposeResult:
        s, p = self.session.saved, self.session.pending
        marked = set(changes(s.order, p.order))
        names = p.screens
        count = len(names) or 3
        before = screens(s.order, s.screens or names, 14, " ", heads=False).split("\n")
        now = screens(p.order, names, 14, " ", mark=marked, heads=False).split("\n")
        tops = " ".join(nickname(k, count).ljust(14) for k in sides(p.order, count))
        lines = ["[$forge-muted]Before" + " " * 41 + "Now[/]", f"[$forge-muted]{tops}   {tops}[/]"]
        lines += [before[i] + "   " + now[i] for i in range(min(len(before), len(now)))]
        lines.append("")
        for what, old, new in self.session.changes():
            if old == "—":
                lines.append(f"[$forge-ok]{escape(what)} (new):[/] [b]{escape(new)}[/]")
            elif new == "—":
                lines.append(f"[$forge-warn]{escape(what)} removed[/] (it was {escape(old)})")
            else:
                lines.append(f"[$forge-ok]{escape(what)}:[/] {escape(old)} → [b]{escape(new)}[/]")
        lines += ["", "A backup of the old order is kept; the next window you open follows the new one.",
                  "Open windows stay where they are."]
        with Vertical(classes="forge-panel"):
            yield Static("Save the tiling order?", classes="forge-panel-title")
            yield Static("\n".join(lines), id="wf-save-body", classes="forge-panel-body")
            with Horizontal(classes="forge-buttons forge-panel-footer"):
                yield Button("Save (Enter)", id="save", variant="primary")
                yield Button("Cancel (Esc)", id="cancel")

    def on_mount(self) -> None:
        self.query_one("#save", Button).focus()

    def on_button_pressed(self, e: Button.Pressed) -> None:
        e.stop()
        self.dismiss(e.button.id == "save")

    def action_save(self) -> None:
        self.dismiss(True)

    def action_cancel(self) -> None:
        self.dismiss(False)


class ScreensDialog(ForgeModal[list | None]):
    """Which monitor is screen 1 (the main one), 2, 3…: one row each, ← → picks the monitor."""

    BINDINGS = [Binding("escape", "cancel", "", show=False)]

    def __init__(self, current: list[str], monitors: list[str]) -> None:
        super().__init__()
        self.monitors = list(dict.fromkeys(monitors or current))
        self.current = [m for m in current if m in self.monitors]
        for m in self.monitors:
            if m not in self.current:
                self.current.append(m)

    def compose(self) -> ComposeResult:
        count = len(self.monitors)
        with Vertical(classes="forge-panel"):
            yield Static("Your screens", classes="forge-panel-title")
            with Vertical(id="wf-screens-body"):
                yield Static("[$forge-muted]Screen 1 is the main one: the first window opens there.[/]")
                for i, m in enumerate(self.current, 1):
                    yield SettingRow(f"Screen {i} · {nickname(i, count)}",
                                     Choices([(x, x) for x in self.monitors], m, id=f"wf-scr-{i}"), setting=f"s{i}")
                yield Static("", id="wf-screens-problem")
            with Horizontal(classes="forge-buttons forge-panel-footer"):
                yield Button("Use These", id="use", variant="primary")
                yield Button("Cancel (Esc)", id="cancel")

    def picked(self) -> list[str]:
        return [c.value for c in self.query(Choices)]

    def on_choices_changed(self, e: Choices.Changed) -> None:
        e.stop()
        twice = len(set(self.picked())) != len(self.picked())
        self.query_one("#wf-screens-problem", Static).update(
            "[$forge-warn]A monitor is picked twice: each screen needs its own.[/]" if twice else "")

    def on_button_pressed(self, e: Button.Pressed) -> None:
        e.stop()
        if e.button.id == "use":
            if len(set(self.picked())) != len(self.picked()):
                self.notify("A monitor is picked twice.", severity="warning")
                return
            self.dismiss(self.picked())
        else:
            self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)


class SaveFirstDialog(ForgeModal[bool | None]):
    BINDINGS = [Binding("escape", "stay", "", show=False), Binding("y", "yes", "", show=False),
                Binding("n", "no", "", show=False)]

    def __init__(self, n: int) -> None:
        super().__init__()
        self._n = n

    def compose(self) -> ComposeResult:
        with Vertical(classes="forge-panel"):
            yield Static("Save your changes before quitting?", classes="forge-panel-title")
            yield Static(f"[$forge-warn b]{self._n} change{'s are' if self._n != 1 else ' is'} not saved yet.[/]\n"
                         "Yes saves them (with the review first). No quits; the order stays as it was.")
            with Horizontal(classes="forge-buttons forge-panel-footer"):
                yield Button("Yes, Save (y)", id="q-yes", variant="primary")
                yield Button("No, Quit (n)", id="q-no")
                yield Button("Stay (Esc)", id="q-stay")

    def on_mount(self) -> None:
        self.query_one("#q-yes", Button).focus()

    def on_button_pressed(self, e: Button.Pressed) -> None:
        e.stop()
        self.dismiss({"q-yes": True, "q-no": False}.get(e.button.id))

    def action_yes(self) -> None:
        self.dismiss(True)

    def action_no(self) -> None:
        self.dismiss(False)

    def action_stay(self) -> None:
        self.dismiss(None)


# ---- 1 · Mode ---------------------------------------------------------------------------------------

class ModeView(VerticalScroll):
    FORGE_HINTS = [("← →", "choose"), ("f", "Floating"), ("t", "Tiling"), MENU_HINT]

    def __init__(self, session: Session, **kw) -> None:
        super().__init__(**kw)
        self.session = session

    def compose(self) -> ComposeResult:
        now = Static("", id="wf-now", classes="wf-box")
        now.border_title = "Right now"
        yield now
        yield SettingRow("How windows open", Choices([("floating", "Floating Windows"), ("tiling", "Tiling Windows")],
                                                     self.session.windows.mode, id="wf-mode"), setting="mode")
        yield Static("[b]Floating[/]           [$forge-muted]each window on its own, above the others, any size, anywhere[/]\n"
                     "                   [$forge-muted]its options: the Floating page (f)[/]\n"
                     "[b]Tiling[/]             [$forge-muted]each window takes the next free spot of the grid, in your order[/]\n"
                     "                   [$forge-muted]its options and the order: the Tiling page (t)[/]")
        when = Static("[b]It happens at once[/], like the bar's button, and stays after a restart.\n"
                      "[$forge-muted]To floating:[/] each window in the grid floats where it is, at its size.\n"
                      "[$forge-muted]To tiling:[/]   the windows that floating mode floated go back into the grid; dialogs,\n"
                      "             small tools and the ones you floated by hand stay floating.\n"
                      "[$forge-muted]The same switch as the bar's button: change one, the other follows.[/]",
                      classes="wf-box")
        when.border_title = "When you switch"
        yield when

    def on_mount(self) -> None:
        self.refresh_view()

    def refresh_view(self) -> None:
        w = self.session.windows
        box = self.query_one("#wf-now", Static)
        box.set_class(w.mode == "floating", "-floating")
        if w.mode == "floating":
            box.update("[$forge-ok b]● Floating windows[/]   [$forge-muted]new windows open on their own, near the "
                       f"top-left, each a step ({w.step} px) down and right of the last; drag them where you like[/]")
        else:
            box.update("[$forge-accent b]▦ Tiling windows[/]   [$forge-muted]each new window takes the next free "
                       "quarter of your order (the Tiling page)[/]")
        self.query_one("#wf-mode", Choices).set_value(w.mode, announce=False)

    def on_choices_changed(self, e: Choices.Changed) -> None:
        if e.control.id == "wf-mode":
            e.stop()
            self.app.set_mode(e.value)


# ---- 2 · Floating -----------------------------------------------------------------------------------

class FloatingView(VerticalScroll):
    FORGE_HINTS = [("← →", "choose"), ("o", "snap on/off"), ("m t", "other pages"), MENU_HINT]
    BINDINGS = [Binding("o", "snap", show=False)]

    def __init__(self, session: Session, **kw) -> None:
        super().__init__(**kw)
        self.session = session

    def compose(self) -> ComposeResult:
        w = self.session.windows
        yield SettingRow("Step to the next one", Choices([(n, n) for n in STEPS], w.step_name(), id="wf-step"),
                         setting="step", note="24 · 32 · 48 px: each new window opens this far down and to the "
                                              "right of the last")
        yield SettingRow("Win + arrows snap", Toggle(w.snap, id="wf-snap"), setting="snap",
                         note="Win + ← → ↑ ↓ puts the window on that half of its screen. Off: those keys move the "
                              "focus instead")
        box = Static("[$forge-muted]New windows:[/] open near the top-left, on top of the others.\n"
                     "[$forge-muted]A click on a window:[/] brings it to the front; the others go behind it. "
                     "Nothing is minimised.\n"
                     "[$forge-muted]Our title bar:[/] drag to move · double click = maximize, again = back · "
                     "right click = the window menu.\n"
                     "[$forge-muted]Win + Shift + Space:[/] floats or un-floats one window by hand, in either mode.",
                     classes="wf-box")
        box.border_title = "Always on"
        yield box
        yield Static("[$forge-muted]These act at once and are kept: no Save needed.[/]")

    def refresh_view(self) -> None:
        w = self.session.windows
        self.query_one("#wf-step", Choices).set_value(w.step_name(), announce=False)
        self.query_one("#wf-snap", Toggle).set_value(w.snap, announce=False)

    def on_choices_changed(self, e: Choices.Changed) -> None:
        if e.control.id == "wf-step":
            e.stop()
            self.app.set_floating(step=STEPS[e.value])

    def on_toggle_changed(self, e: Toggle.Changed) -> None:
        if e.control.id == "wf-snap":
            e.stop()
            self.app.set_floating(snap=e.value)

    def action_snap(self) -> None:
        self.query_one("#wf-snap", Toggle).flip()


# ---- 3 · Tiling: the order list ---------------------------------------------------------------------

class OrderList(Static, can_focus=True):
    """The fill order, one window a row. ↑ ↓ pick · ← → screen · Space quarter · + - move · a d add/remove ·
    r back to the saved order. Every edit is made right again (tidy_edit) and posts Edited."""

    FORGE_HINTS = [("↑ ↓", "pick"), ("← →", "screen"), ("Space", "quarter"), ("+ -", "move"),
                   ("a d", "add/remove"), ("F10", "save")]

    class Edited(Message):
        pass

    def __init__(self, session: Session, **kw) -> None:
        super().__init__("", **kw)
        self.session = session
        self.pick = 0

    @property
    def order(self) -> list[tuple[int, str]]:
        return self.session.pending.order

    def count(self) -> int:
        return len(self.session.pending.screens) or 3

    def on_mount(self) -> None:
        self.draw()

    def draw(self) -> None:
        o, names = self.order, self.session.pending.screens
        self.pick = max(0, min(self.pick, len(o) - 1))
        rows = ["[$forge-muted]  #  Screen   Quarter[/]"]
        for i, (s, spot) in enumerate(o):
            txt = f"{i + 1:>3}  {screen_words(s, names):<7}  {SPOT_WORDS[spot]:<13}"
            rows.append(f"[reverse $forge-accent]{escape(txt)}[/]" if i == self.pick and self.has_focus
                        else (f"[b]{escape(txt)}[/]" if i == self.pick else escape(txt)))
        if not o:
            rows.append("[$forge-muted]  empty: press a to add a window[/]")
        self.update("\n".join(rows))

    def on_focus(self) -> None:
        self.draw()

    def on_blur(self) -> None:
        self.draw()

    def _edit(self, new: list[tuple[int, str]], pick: int | None = None) -> None:
        self.session.pending.order = tidy_edit(new)
        if pick is not None:
            self.pick = pick
        self.draw()
        self.post_message(self.Edited())

    def on_key(self, event) -> None:
        k, o, i = event.key, list(self.order), self.pick
        handled = True
        if k == "up":
            self.pick = max(0, i - 1)
            self.draw()
            self.post_message(self.Edited())
        elif k == "down":
            self.pick = min(len(o) - 1, i + 1)
            self.draw()
            self.post_message(self.Edited())
        elif k in ("left", "right") and o:
            self.other_screen(-1 if k == "left" else 1)
        elif k == "space" and o:
            self.next_quarter()
        elif k in ("plus", "equals_sign") and o and i > 0:      # + moves it up (earlier)
            o[i - 1], o[i] = o[i], o[i - 1]
            self._edit(o, i - 1)
        elif k in ("minus", "underscore") and o and i < len(o) - 1:
            o[i + 1], o[i] = o[i], o[i + 1]
            self._edit(o, i + 1)
        elif k == "a":
            self.add()
        elif k == "d" and o:
            del o[i]
            self._edit(o, min(i, len(o) - 1))
        elif k == "r":
            self.app.back_to_saved()
        else:
            handled = False
        if handled:
            event.stop()
            event.prevent_default()

    def other_screen(self, step: int) -> None:
        o, i, n = list(self.order), self.pick, self.count()
        s, _spot = o[i]
        for k in range(1, n + 1):
            t = (s - 1 + step * k) % n + 1
            if t == s:
                break
            mine = [x for j, x in enumerate(o) if x[0] == t and j != i]
            if len(mine) >= PER_SCREEN:
                continue
            before = [x for x in o[:i] if x[0] == t]
            spot = WHOLE if not before else free_quarters(o, t, skip=i)[0]
            o[i] = (t, spot)
            self._edit(o)
            return
        self.app.notify("Every other screen already has its 4 windows.", severity="warning")

    def next_quarter(self) -> None:
        o, i = list(self.order), self.pick
        s, spot = o[i]
        if spot == WHOLE:
            self.app.notify("A screen's first window takes the whole screen. Move another one up (+) to change that.",
                            timeout=6)
            return
        free = free_quarters(o, s, skip=i)
        ring = [q for q in QUARTERS if q in free or q == spot]
        o[i] = (s, ring[(ring.index(spot) + 1) % len(ring)])
        if o[i][1] == spot:
            self.app.notify("No other quarter is free on that screen.", timeout=4)
            return
        self._edit(o)

    def add(self) -> None:
        o, n = list(self.order), self.count()
        start = o[self.pick][0] if o else 1
        for k in range(n):
            s = (start - 1 + k) % n + 1
            used = [x for x in o if x[0] == s]
            if len(used) < PER_SCREEN:
                o.append((s, WHOLE if not used else free_quarters(o, s)[0]))
                self._edit(o, len(o) - 1)
                return
        self.app.notify("Every screen has its 4 windows: the order is full. New windows then go round as tabs.",
                        timeout=6)


class TilingView(VerticalScroll):
    FORGE_HINTS = OrderList.FORGE_HINTS + [MENU_HINT]
    BINDINGS = [Binding("s", "screens", show=False)]

    def __init__(self, session: Session, **kw) -> None:
        super().__init__(**kw)
        self.session = session

    def compose(self) -> ComposeResult:
        p = self.session.pending
        yield SettingRow("Window Placement", Toggle(p.enabled, id="wf-placement"), setting="enabled",
                         note="Off: Sway's own way (each new window splits the one in focus)")
        with Horizontal(id="wf-screens-line"):
            yield Static("", id="wf-screens-names")
            yield Button("Change (s)", id="wf-screens")
        with Horizontal(id="wf-order-row"):
            yield OrderList(self.session, id="wf-order")
            yield Static("", id="wf-picture")
        with Horizontal(classes="wf-buttons"):
            yield Button("Up (+)", id="wf-up")
            yield Button("Down (-)", id="wf-down")
            yield Button("Add (a)", id="wf-add")
            yield Button("Remove (d)", id="wf-remove")
            yield Button("Back to my saved order (r)", id="wf-back")
        yield Static("", id="wf-problems")
        yield Static("[$forge-muted]Every screen is 2x2. Pick each window's screen and quarter, in any order; up to "
                     "four per screen.\nA screen's first window takes the whole screen; the next ones split it.\n"
                     "Once every quarter is taken, new windows stack as tabs, round the same order.[/]")

    def on_mount(self) -> None:
        self.refresh_view()

    def refresh_view(self) -> None:
        p = self.session.pending
        names = p.screens
        count = len(names) or 3
        line = "  ".join(f"[b]{i}[/] · {nickname(i, count)} · {escape(n)}" for i, n in enumerate(names, 1))
        self.query_one("#wf-screens-names", Static).update(
            "[b]Your screens[/]   " + (line or "[$forge-warn]none picked yet: press s[/]") + "   ")
        lst = self.query_one(OrderList)
        lst.draw()
        self.query_one("#wf-picture", Static).update(
            screens(p.order, names, mark=set(changes(self.session.saved.order, p.order)), pick=lst.pick + 1))
        self.query_one("#wf-placement", Toggle).set_value(p.enabled, announce=False)
        probs = p.problems()
        self.query_one("#wf-problems", Static).update(
            "\n".join(f"⚠ {escape(x)}" for x in probs) if probs else "")

    def on_order_list_edited(self, e: OrderList.Edited) -> None:
        e.stop()
        self.refresh_view()
        self.app.refresh_state()

    def on_toggle_changed(self, e: Toggle.Changed) -> None:
        if e.control.id == "wf-placement":
            e.stop()
            self.session.pending.enabled = e.value
            self.app.refresh_state()

    def on_button_pressed(self, e: Button.Pressed) -> None:
        keys = {"wf-up": "plus", "wf-down": "minus", "wf-add": "a", "wf-remove": "d", "wf-back": "r"}
        if e.button.id in keys:
            e.stop()
            lst = self.query_one(OrderList)
            lst.on_key(_Key(keys[e.button.id]))
        elif e.button.id == "wf-screens":
            e.stop()
            self.action_screens()

    def action_screens(self) -> None:
        self.app.pick_screens()


class _Key:
    """A key press from a button, for OrderList.on_key."""

    def __init__(self, key: str) -> None:
        self.key = key

    def stop(self) -> None:
        pass

    def prevent_default(self) -> None:
        pass


# ---- the app ----------------------------------------------------------------------------------------

class WindowForgeApp(ForgeApp):
    APP_NAME = f"windowForge {__version__} · how windows open and where they go"
    SHOW_HINT_BAR = True
    SHOW_CHANGES_BAR = True
    CSS = WF_CSS
    LICENSE_NOTICE = GPL3_NOTICE
    MENU = [
        {"id": "mode", "title": "Mode", "kind": "section"},
        {"id": "floating", "title": "Floating", "kind": "section"},
        {"id": "tiling", "title": "Tiling", "kind": "section"},
        {"id": "help", "title": "Help", "kind": "menu", "items": [
            ("Manual", "m", "manual"), ("Keys", "k", "shortcuts"), ("License", "l", "license"),
            ("About", "a", "about")]},
        {"id": "quit", "title": "Quit", "kind": "action", "action": "quit"},
    ]
    SHORTCUTS = [
        ("1-4, Ctrl+letter", "go to a menu entry: 1 Mode · 2 Floating · 3 Tiling · 4 Help"),
        ("m f t", "the Mode, Floating or Tiling page"),
        ("← →", "choose (the mode, the step); on the order list: the window's screen"),
        ("o", "Floating page: Win + arrows snap on or off"),
        ("↑ ↓", "the order list: pick a window"),
        ("Space", "the order list: the window's next free quarter"),
        ("+ -", "the order list: move the window earlier or later"),
        ("a / d", "the order list: add a window / remove it"),
        ("r", "the order list: back to my saved order"),
        ("s", "Tiling page: which monitor is screen 1, 2, 3"),
        ("Tab / Shift+Tab", "next / previous field or button"),
        ("F10", "save the tiling order, with a review first"),
        ("Esc", "close a window"),
        ("F1 or Ctrl+H", "Help: the manual, the keys"),
        ("?", "this list"),
        ("Q or Ctrl+Q", "quit; asks to save anything not saved (not inside hypeForge Settings)"),
    ]
    HINTS = [MENU_HINT, ("F10", "save"), ("?", "all keys")]
    BINDINGS = [
        Binding("f10", "save", show=False, priority=True),
        Binding("question_mark", "act('shortcuts')", show=False),
        Binding("m", "activate('mode')", show=False),
        Binding("f", "activate('floating')", show=False),
        Binding("t", "activate('tiling')", show=False),
        Binding("q", "act('quit')", show=False),
    ]

    def __init__(self, windows: Windows | None = None, placement: Placement | None = None, *,
                 live: bool = True, hands: Hands | None = None, **kw) -> None:
        self.live = live                     # False in tests: nothing is written or switched
        self.hands = hands or Hands()
        p = placement or Placement.load()
        if not p.screens and live:
            p.screens = self.hands.monitors()
        self.session = Session(windows or Windows.load(), p)
        self.ABOUT = {
            "name": "windowForge", "version": __version__,
            "tagline": "How windows open and where they go: floating or tiling, and your own order.",
            "description": "Part of the Forge Suite for KognogOS, on Sway. hypeForge's own applets do the work: "
                           "the window mode and Window Placement.",
            "authors": "jetomev (Javier) · Claude (Anthropic), co-developer",
            "license": "GPL-3.0-or-later",
            "links": [("Code", "https://github.com/jetomev/forge-suite/tree/main/windowforge")],
        }
        super().__init__(**kw)

    def compose_sections(self) -> ComposeResult:
        yield ModeView(self.session, id="sec-mode")
        yield FloatingView(self.session, id="sec-floating")
        yield TilingView(self.session, id="sec-tiling")

    def on_mount(self) -> None:
        super().on_mount()
        self.refresh_state()
        if self.live:
            self.set_interval(2.0, self.follow_file)

    def follow_file(self) -> None:
        """The bar's button (or `hypeforge-layout`) switched the mode while the page is open: follow it."""
        now = Windows.load()
        if now == self.session.windows:
            return
        self.session.windows = now
        self.query_one(ModeView).refresh_view()
        self.query_one(FloatingView).refresh_view()
        self.refresh_state()

    def on_action(self, action_id: str) -> None:
        if action_id == "manual":
            pages = load_pages(MANUAL_DIR) if os.path.isdir(MANUAL_DIR) else []
            if not pages:
                self.notify("The manual isn't installed.", severity="warning")
                return
            self.show_manual("windowForge manual", pages)

    def on_section_shown(self, section_id: str) -> None:
        view = {"mode": ModeView, "floating": FloatingView, "tiling": TilingView}.get(section_id)
        if view:
            self.query_one(view).refresh_view()
        if section_id == "tiling":
            self.call_after_refresh(self.query_one(OrderList).focus)

    def refresh_state(self) -> None:
        n = self.session.change_count
        mode = self.session.windows.mode
        self.set_title_status(f"{os.environ.get('USER', '')} · {mode} · " +
                              (f"{n} change{'s' if n != 1 else ''} waiting" if n else "nothing changed yet"))
        if n:
            self.changes_bar.show(f"{n} change{'s' if n != 1 else ''} to the tiling order not saved yet", "changed",
                                  [("Save Changes (F10)", "wf-save", True), ("Discard Changes", "wf-discard", False)])
        else:
            self.changes_bar.hide()

    def on_button_pressed(self, e: Button.Pressed) -> None:
        if e.button.id == "wf-save":
            self.action_save()
        elif e.button.id == "wf-discard":
            self.back_to_saved()

    def back_to_saved(self) -> None:
        if not self.session.change_count:
            self.notify("Nothing to undo: this is your saved order.", timeout=4)
            return
        self.session.pending = copy.deepcopy(self.session.saved)
        self.query_one(OrderList).session = self.session
        self.query_one(TilingView).refresh_view()
        self.refresh_state()
        self.notify("Back to your saved order. Nothing was changed.")

    # -- at once: the mode and the floating options ----------------------------------------------------
    def set_mode(self, mode: str) -> None:
        w = self.session.windows
        if mode == w.mode:
            return
        if self.live:
            ok, why = self.hands.switch_mode(mode)
            if not ok:                       # no hypeForge (or Sway): the file only, for the next login
                try:
                    copy.replace(w, mode=mode).save()
                except OSError as err:
                    self.notify(f"{err}. Nothing was changed.", title="Not switched", severity="error")
                    self.query_one(ModeView).refresh_view()
                    return
                self.notify(f"Saved for your next login ({why}).", severity="warning", timeout=8)
            self.session.windows = Windows.load()
        else:
            w.mode = mode
        self.session.windows.mode = mode
        self.query_one(ModeView).refresh_view()
        self.refresh_state()
        self.notify("Floating windows now." if mode == "floating" else "Tiling windows now.", timeout=4)

    def set_floating(self, *, step: int | None = None, snap: bool | None = None) -> None:
        # live: from the file, so a mode the bar's button just switched is never written back
        w = Windows.load() if self.live else copy.deepcopy(self.session.windows)
        if step is not None:
            w.step = step
        if snap is not None:
            w.snap = snap
        try:
            if self.live:
                w.save()
        except OSError as err:
            self.notify(f"{err}. Nothing was changed.", title="Not saved", severity="error")
            self.query_one(FloatingView).refresh_view()
            return
        self.session.windows = w
        self.query_one(ModeView).refresh_view()
        self.notify(f"Step: {w.step_name().lower()} ({w.step} px)." if step is not None else
                    ("Win + arrows snap the window." if w.snap else "Win + arrows move the focus."), timeout=4)

    # -- Your screens ----------------------------------------------------------------------------------
    @work(exclusive=True, group="wf-screens")
    async def pick_screens(self) -> None:
        monitors = self.hands.monitors() if self.live else list(self.session.pending.screens)
        if not monitors and not self.session.pending.screens:
            self.notify("No monitors found: Sway isn't running here.", severity="warning")
            return
        picked = await self.push_screen_wait(ScreensDialog(self.session.pending.screens, monitors))
        if picked is None:
            return
        self.session.pending.screens = picked
        self.query_one(TilingView).refresh_view()
        self.refresh_state()

    # -- save (a pop-up with the screens before and now) ------------------------------------------------
    @work(exclusive=True, group="wf-save")
    async def action_save(self) -> None:
        await self._save()

    async def _save(self) -> bool:
        if not self.session.change_count:
            self.notify("Nothing to save: no changes.")
            return False
        probs = self.session.pending.problems()
        if probs:
            self.notify("; ".join(probs), title="Can't save yet", severity="warning", timeout=8)
            return False
        if not await self.push_screen_wait(SaveDialog(self.session)):
            return False
        try:
            backup = self.session.pending.save() if self.live else None
        except (OSError, ValueError) as err:
            self.notify(f"{err}. Nothing was written.", title="Not saved", severity="error")
            return False
        self.session.saved = copy.deepcopy(self.session.pending)
        note = ""
        if self.live:
            ok, why = self.hands.reload_placement()
            note = " Window Placement uses it now." if ok else f" Window Placement didn't reload ({why}): it reads it at your next login."
        self.query_one(TilingView).refresh_view()
        self.refresh_state()
        self.notify("Saved" + (" (old one backed up)." if backup else ".") + note, title="Saved", timeout=6)
        return True

    def before_quit(self) -> bool:
        n = self.session.change_count
        if not n:
            return True
        self.push_screen(SaveFirstDialog(n), self._after_quit_choice)
        return False

    def _after_quit_choice(self, choice: bool | None) -> None:
        if choice is None:
            return
        if choice is False:
            self.exit()
            return
        self.save_then_quit()

    @work(exclusive=True, group="wf-quit")
    async def save_then_quit(self) -> None:
        if await self._save():
            self.exit()
        else:
            self.notify("Not saved, so windowForge stays open.", timeout=6)


def needs(*, environ=None, swaymsg: str = "swaymsg") -> list:
    return [
        sway_session("windowForge sets how windows open on Sway (through hypeForge).",
                     "Continue to edit the settings anyway: they take effect at your next Sway login.",
                     optional=True, environ=environ, swaymsg=swaymsg),
    ]


def main(*, ask=None) -> int:
    if not start_check("windowForge", needs(), ask=ask):
        return 2
    WindowForgeApp().run()
    return 0
