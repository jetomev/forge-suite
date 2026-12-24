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
from .picture import drawing, fill, free_spots, nickname, screens, sides, spot_at
from .settings import SPOT_WORDS, STEPS, Placement, Windows, changes

MANUAL_DIR = os.path.join(os.path.dirname(__file__), "manual")

WF_CSS = FORGE_CSS + """
.wf-box { height: auto; border: round $forge-border; border-title-color: $forge-accent; border-title-style: bold;
          padding: 0 1; margin: 1 1 1 0; }
#wf-now.-floating { border: round $forge-ok; border-title-color: $forge-ok; }
.wf-note { color: $forge-muted; height: auto; padding: 0 0 0 20; }
.wf-buttons { height: auto; padding: 0 0 0 1; }
.wf-buttons Button { height: 1; border: none; margin: 0 1 0 0; padding: 0; min-width: 6;
                     background: $forge-button-bg; color: $forge-button; }
.wf-buttons Button:hover { background: $forge-button-hover; }
.wf-buttons Button.-primary { background: $forge-primary-bg; color: $forge-primary; }
.wf-buttons Button:focus { background: $forge-focus-bg; color: $forge-focus; }
#wf-pick-row { margin: 0 0 1 0; }
#wf-pick-words { width: auto; padding: 0 2 0 0; }
#wf-where { height: auto; padding: 0 0 0 1; }
#wf-picture { height: 11; margin: 0 0 0 1; }
#wf-spots { margin: 0 0 1 0; }
#wf-screens-names { height: auto; padding: 0 0 0 1; }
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
                                                     self.session.windows.mode, id="wf-mode"), setting="mode",
                         stacked=True)                  # under its label: cut off beside it in a narrow pane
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


# ---- 3 · Tiling: pick a screen, click where the next window goes (D-9) ---------------------------------

class ScreenPicture(Static, can_focus=True):
    """The picked screen, big. The next window is shown in green at the spot aimed at: the pointer or the
    arrows aim, a click or Enter puts it there."""

    FORGE_HINTS = [("← →", "spot"), ("Enter", "add"), ("n", "next screen"), ("u", "undo"), ("F10", "save")]
    ROWS, WIDEST = 11, 64

    class Add(Message):
        def __init__(self, spot: str) -> None:
            super().__init__()
            self.spot = spot

    def __init__(self, **kw) -> None:
        super().__init__("", **kw)
        self.order: list[tuple[int, str]] = []
        self.on_screen = 1
        self.spots: list[tuple[str, str]] = []
        self.aim = 0

    def show(self, order: list[tuple[int, str]], screen: int) -> None:
        self.order, self.on_screen = list(order), screen
        self.spots = free_spots(order, screen)
        self.aim = 1 if len(self.spots) > 1 and self.spots[1][0] == "Right" else 0
        self.draw()

    @property
    def columns(self) -> int:
        return max(24, min(self.WIDEST, self.size.width or self.WIDEST))

    def draw(self) -> None:
        order, new = self.order, None
        if self.spots:
            order = order + [(self.on_screen, self.spots[self.aim][1])]
            new = len(order)
        self.update(drawing(fill(order, self.on_screen), self.columns, self.ROWS, new))

    def aim_at(self, i: int) -> None:
        if i != self.aim and i < len(self.spots):
            self.aim = i
            self.draw()

    def on_resize(self) -> None:
        self.draw()

    def under(self, event) -> int | None:
        return spot_at(self.spots, event.x / self.columns, event.y / self.ROWS) if self.spots else None

    def on_mouse_move(self, event) -> None:
        i = self.under(event) if event.x < self.columns else None
        if i is not None:
            self.aim_at(i)

    def on_click(self, event) -> None:
        if event.x >= self.columns:
            return
        event.stop()
        i = self.under(event)
        if i is not None:
            self.post_message(self.Add(self.spots[i][1]))
        elif self.spots:
            self.app.notify("That spot is already taken. The buttons under the screen show the free ones.", timeout=5)
        else:
            self.app.notify("This screen is full. Pick another screen, or press Undo Last.", timeout=5)

    def on_key(self, event) -> None:
        step = {"left": -1, "up": -1, "right": 1, "down": 1}.get(event.key)
        if step and self.spots:
            self.aim_at((self.aim + step) % len(self.spots))
        elif event.key in ("enter", "space") and self.spots:
            self.post_message(self.Add(self.spots[self.aim][1]))
        else:
            return
        event.stop()
        event.prevent_default()


class TilingView(VerticalScroll):
    FORGE_HINTS = ScreenPicture.FORGE_HINTS + [MENU_HINT]
    BINDINGS = [Binding("n", "next_screen", show=False), Binding("u", "undo", show=False),
                Binding("c", "clear", show=False), Binding("x", "start_over", show=False),
                Binding("r", "saved", show=False), Binding("s", "screens", show=False)]

    def __init__(self, session: Session, **kw) -> None:
        super().__init__(**kw)
        self.session = session
        self.on_screen = 1                              # 1-based, as in the file
        self.history: list[tuple[list, int]] = []       # (the order, the screen shown) before each step

    def screens_shown(self) -> list[int]:
        p = self.session.pending
        return sides(p.order, len(p.screens) or 3)

    def compose(self) -> ComposeResult:
        p = self.session.pending
        with Horizontal(classes="wf-buttons", id="wf-pick-row"):
            yield Static("[b]1. Pick a screen[/]", id="wf-pick-words")
            for s in range(1, max(self.screens_shown()) + 1 if p.screens or p.order else 4):
                yield Button("", id=f"wf-screen-{s}")
        yield Static("", id="wf-where")
        yield ScreenPicture(id="wf-picture")
        with Horizontal(classes="wf-buttons", id="wf-spots"):
            for i in range(3):
                yield Button("", id=f"wf-spot-{i}")
        with Horizontal(classes="wf-buttons"):
            yield Button("Undo Last", id="wf-undo")
            yield Button("Clear This Screen", id="wf-clear")
            yield Button("Start Over", id="wf-over")
            yield Button("Save", id="wf-save-here", variant="primary")
        yield Static("", id="wf-problems")
        yield SettingRow("Window Placement", Toggle(p.enabled, id="wf-placement"), setting="enabled",
                         note="Off: Sway's own way (each new window splits the one in focus)")
        yield Static("", id="wf-screens-names")
        with Horizontal(classes="wf-buttons"):
            yield Button("Change Your Screens", id="wf-screens")

    def on_mount(self) -> None:
        left_to_right = [f"#wf-screen-{s}" for s in self.screens_shown()]
        for a, b in zip(left_to_right, left_to_right[1:]):          # as they sit on the desk: Left, Middle, Right
            self.query_one("#wf-pick-row").move_child(self.query_one(b), after=self.query_one(a))
        self.refresh_view()

    def refresh_view(self) -> None:
        p = self.session.pending
        names, count = p.screens, len(p.screens) or 3
        shown = self.screens_shown()
        if self.on_screen not in shown:
            self.on_screen = 1
        for b in self.query("#wf-pick-row Button").results(Button):
            s = int(b.id.rsplit("-", 1)[1])
            b.display = s in shown
            b.label = f"{'● ' if s == self.on_screen else ''}{nickname(s, count)}"
            b.variant = "primary" if s == self.on_screen else "default"
            b.refresh(layout=True)
        pic = self.query_one(ScreenPicture)
        pic.show(p.order, self.on_screen)
        where = nickname(self.on_screen, count)
        self.query_one("#wf-where", Static).update(
            f"[b]2. Click where window {len(p.order) + 1} goes[/]" if pic.spots else
            f"[b]{where} is full.[/] [$forge-muted]Pick another screen, or save.[/]")
        for i in range(3):
            b = self.query_one(f"#wf-spot-{i}", Button)
            b.display = i < len(pic.spots)
            if b.display:
                b.label = f"+ {pic.spots[i][0]}"
                b.refresh(layout=True)              # the new words can be longer than the old ones
        if self.app.focused is not None and not self.app.focused.display:
            pic.focus()
        line = " · ".join(f"{nickname(s, count)} is {escape(names[s - 1])}" for s in shown if s <= len(names))
        self.query_one("#wf-screens-names", Static).update(
            f"[$forge-muted]{line}[/]" if line else "[$forge-warn]No screens picked yet.[/]")
        self.query_one("#wf-placement", Toggle).set_value(p.enabled, announce=False)
        probs = p.problems() if p.order else []
        notes = [f"⚠ {escape(x)}" for x in probs]
        if not p.enabled:
            notes.append("⚠ Window Placement is off, so this order isn't used.")
        elif self.session.windows.mode == "floating":
            notes.append("⚠ Windows are floating now. This order works once you pick Tiling on the Mode page.")
        self.query_one("#wf-problems", Static).update("\n".join(notes))

    # -- each step can be undone ------------------------------------------------------------------------
    def _set_order(self, new: list[tuple[int, str]]) -> None:
        p = self.session.pending
        if new == p.order:
            return
        self.history.append((list(p.order), self.on_screen))
        p.order = new
        self._drawn()

    def _drawn(self) -> None:
        self.refresh_view()
        self.app.refresh_state()

    def add(self, spot: str) -> None:
        self._set_order(self.session.pending.order + [(self.on_screen, spot)])
        self.query_one(ScreenPicture).focus()

    def show_screen(self, s: int) -> None:
        self.on_screen = s
        self.refresh_view()

    def forget_steps(self) -> None:
        self.history.clear()

    def on_screen_picture_add(self, e: ScreenPicture.Add) -> None:
        e.stop()
        self.add(e.spot)

    def on_descendant_focus(self, e) -> None:
        """Tab to a spot's button: the drawing shows that spot."""
        i = (e.widget.id or "").removeprefix("wf-spot-")
        if i.isdigit():
            self.query_one(ScreenPicture).aim_at(int(i))

    def on_toggle_changed(self, e: Toggle.Changed) -> None:
        if e.control.id == "wf-placement":
            e.stop()
            self.session.pending.enabled = e.value
            self._drawn()

    def on_button_pressed(self, e: Button.Pressed) -> None:
        e.stop()
        name = e.button.id or ""
        if name.startswith("wf-screen-"):
            self.show_screen(int(name.rsplit("-", 1)[1]))
        elif name.startswith("wf-spot-"):
            spots, i = self.query_one(ScreenPicture).spots, int(name[-1])
            if i < len(spots):
                self.add(spots[i][1])
        else:
            {"wf-undo": self.action_undo, "wf-clear": self.action_clear, "wf-over": self.action_start_over,
             "wf-save-here": self.app.action_save, "wf-screens": self.action_screens}[name]()

    def action_next_screen(self) -> None:
        shown = self.screens_shown()
        self.show_screen(shown[(shown.index(self.on_screen) + 1) % len(shown)])

    def action_undo(self) -> None:
        if not self.history:
            self.app.notify("Nothing to undo yet.", timeout=4)
            return
        self.session.pending.order, self.on_screen = self.history.pop()
        self._drawn()

    def action_clear(self) -> None:
        self._set_order([x for x in self.session.pending.order if x[0] != self.on_screen])

    def action_start_over(self) -> None:
        self._set_order([])

    def action_saved(self) -> None:
        self.app.back_to_saved()

    def action_screens(self) -> None:
        self.app.pick_screens()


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
        ("← →", "choose (the mode, the step); on the Tiling page's drawing: the next free spot"),
        ("o", "Floating page: Win + arrows snap on or off"),
        ("Enter", "Tiling page: put the next window on the spot shown"),
        ("n", "Tiling page: the next screen"),
        ("u", "Tiling page: undo the last step"),
        ("c / x", "Tiling page: clear this screen / start over"),
        ("r", "Tiling page: back to my saved order"),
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
            self.call_after_refresh(self.query_one(ScreenPicture).focus)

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
        self.query_one(TilingView).forget_steps()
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
