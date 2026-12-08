#!/usr/bin/env python3
"""Writes windowForge's design page from build-drawings.py's checked drawings."""
import importlib.util as _u, os as _o
_here = _o.path.dirname(_o.path.abspath(__file__))
_s = _u.spec_from_file_location("build", _o.path.join(_here, "build-drawings.py")); build = _u.module_from_spec(_s); _s.loader.exec_module(build)

S = build.SCREENS
T = lambda k: build.term(S[k])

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
  <p class="prose">Each with my recommendation in bold. Say "go" and they're all answered that way.</p>
  <ol class="prose">
    <li><b>Three pages:</b> Mode (the switch), Floating (its options), Tiling (Placement and the order). <span class="rec">Recommended: yes.</span></li>
    <li><b>The switch acts at once</b>, like the bar's button, and both stay in step. <span class="rec">Recommended: yes.</span></li>
    <li><b>Floating options</b>, only what works today: the step between new windows (24 · 32 · 48 px), Win + arrows snapping on or off, tuck-away on or off. New windows keep starting top-left (your pick today). These act at once too. <span class="rec">Recommended: yes.</span></li>
    <li><b>The tiling order: you pick the screen, the spot follows.</b> A screen's first window takes the whole screen, its second the right half, its third the bottom right, so the order can never come out impossible. Up to three per screen; fewer is fine (a screen listed once is never split). <span class="rec">Recommended: yes.</span></li>
    <li><b>Which monitor is screen 1, 2 and 3</b> is set on the Tiling page too. <span class="rec">Recommended: yes.</span></li>
    <li><b>Saving the order:</b> F10, a pop-up review, a backup, then Placement reloads: the next window you open follows the new order, and open windows stay where they are. <span class="rec">Recommended: yes.</span></li>
    <li><b>"Your 10/07 Order" button</b> puts your current order back in one press. <span class="rec">Recommended: yes.</span></li>
    <li><b>In hypeForge Settings</b> as the <b>Windows</b> page, right under Look. <span class="rec">Recommended: yes.</span></li>
    <li><b>Window Rules</b> (which apps always float, like the calculator) belong to windowForge too, per D-66, but come in a later version. <span class="rec">Recommended: later.</span></li>
    <li><b>Version:</b> 0.1.0 while it's built, 1.0.0 after your run, then the AUR after your install test. <span class="rec">Recommended: yes.</span></li>
  </ol>
</section>

<section id="mode">
  <h2>1 · Mode</h2>
  <p class="prose">The one switch, and what each mode means. Switching moves the open windows too, exactly like the bar's button does today.</p>
  {T("mode")}
</section>

<section id="floating">
  <h2>2 · Floating</h2>
  <p class="prose">The things floating mode does that you can now turn or tune. The "Always on" box lists what isn't a setting, so you know it's there.</p>
  {T("floating")}
</section>

<section id="tiling">
  <h2>3 · Tiling</h2>
  <p class="prose">Window Placement on or off, which monitor is which, and the fill order. The list on the left is the order; the drawing on the right shows where each window lands on your three screens, and changes as you edit the list.</p>
  {T("tiling")}
</section>

<section id="save">
  <h2>Saving the order</h2>
  <p class="prose">A pop-up, like nightForge's. Here you moved the middle screen's split up, from window 8 to window 4.</p>
  {T("save")}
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
open(out, "w").write(open(_o.path.join(_here, "page-head.html")).read() + body)
print("written", out, len(body), "chars")
