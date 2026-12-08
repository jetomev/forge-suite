#!/usr/bin/env python3
"""Writes windowForge's design page from build-drawings.py's checked drawings."""
import importlib.util as _u, os as _o
_here = _o.path.dirname(_o.path.abspath(__file__))
_s = _u.spec_from_file_location("build", _o.path.join(_here, "build-drawings.py")); build = _u.module_from_spec(_s); _s.loader.exec_module(build)

S = build.SCREENS
T = lambda k: build.term(S[k])

# Each question: its text, then the picks (my recommendation first). Answers save to the page's own
# store, collection "review", one document per question (q1..q10) and per drawing (s-mode..s-save).
QS = [
    ("<b>Three pages:</b> Mode (the switch), Floating (its options), Tiling (Placement and the order).",
     ["Yes, three pages", "One long page instead", "Two: Mode + Floating together, then Tiling"]),
    ("<b>The switch acts at once</b>, like the bar's button, and both stay in step.",
     ["Yes, at once", "Only when I press Save"]),
    ("<b>Floating options</b>, only what works today: the step between new windows (24 · 32 · 48 px), Win + arrows snapping on or off, tuck-away on or off. New windows keep starting top-left (your pick today). These act at once too.",
     ["Yes, these three", "Also let me pick where new windows start", "Fewer: just the step"]),
    ("<b>The tiling order: you pick the screen, the spot follows.</b> A screen's first window takes the whole screen, its second the right half, its third the bottom right, so the order can never come out impossible. Up to three per screen; fewer is fine (a screen listed once is never split).",
     ["Yes, screen only, spot follows", "Let me pick the spot too", "Allow more than three per screen"]),
    ("<b>Which monitor is screen 1, 2 and 3</b> is set on the Tiling page too.",
     ["Yes, on the Tiling page", "Leave it to workspaceForge", "Its own page"]),
    ("<b>Saving the order:</b> F10, a pop-up review, a backup, then Placement reloads: the next window you open follows the new order, and open windows stay where they are.",
     ["Yes, as described", "Also re-place the open windows", "Skip the pop-up, save straight away"]),
    ("<b>\"Your 10/07 Order\" button</b> puts your current order back in one press.",
     ["Yes, keep the button", "Call it \"Reset to default\"", "No button needed"]),
    ("<b>In hypeForge Settings</b> as the <b>Windows</b> page, right under Look.",
     ["Yes, Windows under Look", "Inside Look, as Window Behavior", "Its own spot at the top"]),
    ("<b>Window Rules</b> (which apps always float, like the calculator) belong to windowForge too, per D-66, but come in a later version.",
     ["Later version", "In this first version"]),
    ("<b>Version:</b> 0.1.0 while it's built, 1.0.0 after your run, then the AUR after your install test.",
     ["Yes, that path", "Straight to 1.0.0"]),
]

esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def question(n, text, picks):
    buttons = "".join(
        f'<button type="button" class="pick" data-pick="{esc(p)}" aria-pressed="false">'
        f'{esc(p)}{" <small>my pick</small>" if i == 0 else ""}</button>' for i, p in enumerate(picks))
    return (f'<div class="q" data-doc="q{n}"><p class="qtext"><span class="qn">{n}</span> {text}</p>'
            f'<div class="picks" role="group" aria-label="Question {n} picks">{buttons}</div>'
            f'<label class="say">Your words (optional)<textarea rows="2" placeholder="Explain, change it, or add anything…"></textarea></label>'
            f'<p class="saved" aria-live="polite"></p></div>')


def NOTE(doc):
    return (f'<div class="q note" data-doc="{doc}"><label class="say">Your comments on this screen: what you see, '
            f'what you\'d change<textarea rows="4" placeholder="Write anything about this drawing…"></textarea></label>'
            f'<p class="saved" aria-live="polite"></p></div>')


QUESTIONS = '<div class="qs">' + "".join(question(i, t, p) for i, (t, p) in enumerate(QS, 1)) + "</div>"

STYLE = """<style>
.status { font-size: .95rem; color: var(--muted); }
.status.ok { color: var(--ok-ink); } .status.bad { color: var(--bad-ink); }
.qs { display: grid; gap: 18px; }
.q { background: var(--panel); border: 1px solid var(--rule); border-radius: 10px; padding: 16px 18px; display: grid; gap: 12px; }
.q.note { margin-top: 16px; }
.qtext { margin: 0; }
.qn { display: inline-grid; place-items: center; width: 1.7em; height: 1.7em; border-radius: 50%; background: var(--accent); color: var(--panel); font-weight: 700; margin-right: 6px; }
.picks { display: flex; flex-wrap: wrap; gap: 8px; }
.pick { font: inherit; font-size: .95rem; padding: 8px 14px; border-radius: 999px; border: 1.5px solid var(--accent); background: transparent; color: var(--accent); cursor: pointer; }
.pick small { font-size: .75rem; opacity: .8; margin-left: 4px; }
.pick:hover { background: var(--accent-soft); }
.pick[aria-pressed="true"] { background: var(--accent); color: var(--panel); }
.pick:focus-visible, .say textarea:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.say { display: grid; gap: 6px; font-size: .9rem; color: var(--muted); }
.say textarea { font: inherit; font-size: 1rem; color: var(--fg); background: var(--bg); border: 1px solid var(--rule); border-radius: 8px; padding: 10px 12px; resize: vertical; }
.saved { margin: 0; min-height: 1.2em; font-size: .85rem; color: var(--muted); }
</style>"""

SCRIPT = """<script>
(() => {
  const status = document.getElementById("save-status");
  const boxes = [...document.querySelectorAll(".q[data-doc]")];
  const say = (t, cls) => { status.textContent = t; status.className = "status " + (cls || ""); };
  let col = null;                       // the "review" collection, once loaded
  const state = {}, busy = {}, again = {}, timers = {}, dirty = {};
  boxes.forEach(b => { state[b.dataset.doc] = { pick: "", comment: "" }; });

  const show = box => {
    const s = state[box.dataset.doc];
    box.querySelectorAll(".pick").forEach(p => p.setAttribute("aria-pressed", String(p.dataset.pick === s.pick)));
  };
  const mark = (box, t) => { box.querySelector(".saved").textContent = t; };

  async function save(box) {                  // one write at a time per answer
    const id = box.dataset.doc;
    if (!col) { mark(box, "Not saved: saving isn't available on this view."); return; }
    if (busy[id]) { again[id] = true; return; }
    busy[id] = true; mark(box, "Saving…");
    try {
      await col.doc(id).set({ pick: state[id].pick, comment: state[id].comment, savedAt: new Date().toISOString() });
      mark(box, "Saved " + new Date().toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }));
    } catch (e) { mark(box, "Not saved (" + (e && e.code || "error") + "). Try again in a moment."); }
    busy[id] = false;
    if (again[id]) { again[id] = false; save(box); }
  }

  boxes.forEach(box => {
    const id = box.dataset.doc, ta = box.querySelector("textarea");
    box.querySelectorAll(".pick").forEach(p => p.addEventListener("click", () => {
      dirty[id] = true; state[id].pick = state[id].pick === p.dataset.pick ? "" : p.dataset.pick;
      show(box); save(box);
    }));
    ta.addEventListener("input", () => {
      dirty[id] = true; state[id].comment = ta.value; mark(box, "…");
      clearTimeout(timers[id]); timers[id] = setTimeout(() => save(box), 900);
    });
    ta.addEventListener("blur", () => { if (timers[id]) { clearTimeout(timers[id]); timers[id] = null; save(box); } });
  });

  // Nothing can be written until what's stored has been read (so an early click never wipes an answer).
  boxes.forEach(b => b.querySelectorAll("button, textarea").forEach(el => el.disabled = true));
  const unlock = () => boxes.forEach(b => b.querySelectorAll("button, textarea").forEach(el => el.disabled = false));
  const timer = setTimeout(() => { say("Couldn't reach the saved answers. You can still click and type, but nothing will save: copy your words somewhere before closing.", "bad"); unlock(); }, 10000);

  (async () => {
    const db = await (window.claude?.use ? window.claude.use("db") : Promise.resolve(null)).catch(() => null);
    if (!db) { clearTimeout(timer); say("Saving isn't available on this view (signed out?). You can still click and type, but nothing will save.", "bad"); unlock(); return; }
    try {
      const c = db.collection("review");
      const snap = await c.get();
      clearTimeout(timer);
      snap.docs.forEach(d => {
        const box = boxes.find(b => b.dataset.doc === d.id), v = d.data() || {};
        if (!box || dirty[d.id]) return;   // typed before the load answered: keep it
        state[d.id] = { pick: typeof v.pick === "string" ? v.pick : "", comment: typeof v.comment === "string" ? v.comment : "" };
        box.querySelector("textarea").value = state[d.id].comment;
        show(box);
        if (v.savedAt) mark(box, "Saved earlier");
      });
      col = c; unlock();
      boxes.filter(b => dirty[b.dataset.doc]).forEach(save);
      say("Your answers save as you go.", "ok");
    } catch (e) {
      clearTimeout(timer); unlock();
      say("Couldn't load the saved answers (" + (e && e.code || "error") + "). Nothing will save: copy your words somewhere before closing.", "bad");
    }
  })();
})();
</script>"""

body = f'''
<div class="wrap">

<header class="stack">
  <div class="eyebrow">windowForge · design · for your review, 8 December 2026</div>
  <h1>windowForge, screen by screen</h1>
  <p class="lede prose">How windows open and where they go: floating or tiling, and the options for each. In the terminal, like every Forge app, and the <b>Windows</b> page of hypeForge Settings.</p>
  <p class="prose">Today the floating or tiling switch sits on the bar and in themeForge's Theme Picker. The tiling order is written in a file nobody can edit without a text editor (<code>placement.toml</code>, your order of 7 October). The floating options are fixed in the code. The drawings use your real values today. Every drawing is exactly <b>100 columns</b> wide.</p>
  <nav class="toc" aria-label="Contents">
    <a href="#questions">Questions</a><a href="#mode">Mode</a><a href="#floating">Floating</a><a href="#tiling">Tiling</a><a href="#save">Save</a><a href="#runs">Where it runs</a><a href="#plan">How it gets built</a>
  </nav>
</header>

<section id="questions" class="stack">
  <div class="decide">
    <h3>Your words, 8 December</h3>
    <p><em>"What do you think about adding Window Behavior, and inside of it first of all the switch for either Floating Windows or Tiling Windows. And then for each, options based on what we are allowing them to do."</em> And on the tiling grid: <em>"where we can decide how the … spaces of the screen should behave? meaning the order in which the windows place themselves as they open?"</em></p>
  </div>
  <div class="decide">
    <h3>Already decided · Javier, 8 December</h3>
    <p><b>The name is windowForge</b>, the Windows Forge app your D-66 (9 October) set aside: <em>"Notice I said only workspaces, windows is another Forge app. I like atomized solutions."</em> <b>The Windows drop-down leaves themeForge's Theme Picker</b> once windowForge is done.</p>
  </div>
  <h2>Questions for you</h2>
  <p class="prose">Each one has my picks as buttons, my recommendation first, plus a box for your own words. Pick one, write, or both; tap a picked button again to un-pick it. Everything saves on its own as you go, and I read it straight from this page.</p>
  <p id="save-status" class="status" role="status">Connecting so your answers can save…</p>
  {QUESTIONS}
</section>

<section id="mode">
  <h2>1 · Mode</h2>
  <p class="prose">The one switch, and what each mode means. Switching moves the open windows too, exactly like the bar's button does today.</p>
  {T("mode")}
  {NOTE("s-mode")}
</section>

<section id="floating">
  <h2>2 · Floating</h2>
  <p class="prose">The things floating mode does that you can now turn or tune. The "Always on" box lists what isn't a setting, so you know it's there.</p>
  {T("floating")}
  {NOTE("s-floating")}
</section>

<section id="tiling">
  <h2>3 · Tiling</h2>
  <p class="prose">Window Placement on or off, which monitor is which, and the fill order. The list on the left is the order; the drawing on the right shows where each window lands on your three screens, and changes as you edit the list.</p>
  {T("tiling")}
  {NOTE("s-tiling")}
</section>

<section id="save">
  <h2>Saving the order</h2>
  <p class="prose">A pop-up, like nightForge's. Here you moved the middle screen's split up, from window 8 to window 4.</p>
  {T("save")}
  {NOTE("s-save")}
</section>

<section id="runs">
  <h2>Where it runs</h2>
  <ul class="prose">
    <li><b>Desktop:</b> made for <b>KognogOS's hypeForge desktop on Sway</b>. It edits hypeForge's own window settings, so it has no use on other desktops.</li>
    <li><b>Terminal:</b> a terminal app; any terminal window, and a <b>plain text console</b> too, where it edits the settings for the next login.</li>
    <li><b>Distribution:</b> written for <b>KognogOS</b>; needs Python, Textual and forgekit, plus hypeForge.</li>
  </ul>
</section>

<section id="plan">
  <h2>How it gets built</h2>
  <ol class="prose">
    <li><b>Your answers</b>, and any change to the drawings.</li>
    <li><b>windowForge on forgekit</b>, in <code>windowforge/</code>: the settings, the three pages, the save.</li>
    <li><b>hypeForge:</b> the floating options become real settings (the step, snapping, tuck-away read them); the Settings page; Help.</li>
    <li><b>themeForge:</b> the Windows drop-down leaves the Theme Picker.</li>
    <li><b>Tests</b>, each seen failing first; pictures of every page; tried in the test computer before your desktop.</li>
    <li><b>Your run</b>, a release, and the AUR after your install test.</li>
  </ol>
</section>

</div>
'''

out = _o.path.join(_here, "v0.1.0-screens.html")
open(out, "w").write(open(_o.path.join(_here, "page-head.html")).read() + STYLE + body + SCRIPT)
print("written", out, len(body), "chars")
