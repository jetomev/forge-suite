# Forge Suite — the list

**Target: the first KognogOS release (v1.0, April 2027).** Each section keeps its own detailed list; this one tracks the suite. Updated after every step.

## Waiting for Javier
*Everything this room needs from him, one line each (2026-12-25). In the order I'd take them.*
- [ ] **1. Log out and back in, to start using the new Sway package** (Sway draws your windows and screens; the package is installed since 12/25 1:05 PM, but the old home copy keeps running until you log out). Save your work, close your apps, log out, pick **Sway (hypeForge)**, log in. Then try the three buttons on a floating window's title bar, a double click on that bar, and the Win key alone (opens the launcher). If the login fails, pick **Sway (hypeForge safe mode)**. Need: did all three work? My pick: do it at the next quiet moment, everything open closes, the Claude app too
- [ ] **2. The bar's warning colours: put them on your desktop, and from which temperature?** They're ready. Your PC at rest reads 71 to 74 °C and yellow starts at 70 today, so it would be yellow all the time. Need: a yes, and the numbers. My pick: yes, yellow at 85 and red at 95 [was card hype-07]
- [ ] **3. Go for the Sway disc** (the KognogOS installer disc with Sway and hypeForge instead of KDE, KognogOS #13), next in the order you agreed 12/24. Need: a "go" once point 1 passed. My pick: yes, it's the biggest piece left before 1.0
- [ ] **4. The lock screen for KognogOS 1.0.** Ours, gtklock, says its maker is stopping. The other two are swaylock (you didn't like its ring) and hyprlock. Need: your choice, before 1.0. My pick: none yet; I show you both in the test machine during the clean-up run, then you choose
- [ ] **5. windowForge on a plain text console** (the black screen with no desktop). Need: a two-minute try with me; I give you the steps. My pick: whenever it's handy, nothing waits on it
- [ ] **6. How a package install looks inside nogForge.** You said on 10/4 it's "disrupting" when nog takes over the screen; the options are researched, none picked (`nogforge/TODO.md`, "nog's run inside the UI"). Need: which one, after I show them. My pick: nog running in a panel inside the app; after the Sway disc

## 2026-12-13 — the hypeForge room review (Optimization's plan, Javier's yes)
- [ ] The app-names rule, his answer on the Home Desk (hype-05, 2026-12-24): *"[n]ameKit? windowForge for example. [w]indow is the name, name with small caps all. The "Kit" in this case is [F]orge, with the kit name is Caps."* To do: write it into CLAUDE.md, then check every app's name against it

## 2026-12-24 — the agreed order
- [ ] After the Sway package and the Sway disc: the clean-up run (tray-bench still expects the old coloured icons, a per-app quiet workspace option, desktop entries in the 4 AUR packages) with the lock screen choice. The full theme review and the title bar's look come later
- [ ] The Sway disc needs: `config/profiles.toml` misses 34 packages, sudoForge, the fonts, the tier list package (KognogOS #17), then a first test build in the VM

## 2026-12-10 — the bar's icons, one colour (hypeForge D-132)
- [ ] Bring back the CPU / temperature / disk warning colours, his answer on the Home Desk (hype-03, 2026-12-24): *"Yes, only when something's wrong"*
  - [ ] built on branch `feat/hypeforge-warning-colours` (pushed, not merged, not live; side copy `~/Programs/test-copies/forge-suite-warn`): waits on point 2 at the top. On his yes: his limits + tests, `merge-then-release`, `hypeforge-theme apply`, check the bar, take the side copy down

## 2026-12-07 — floating windows by default (hypeForge D-130, themeForge D-14)
- [ ] His word, 2026-12-16: *"It is sad the top window bar is not pretty compared with the rest of what we are doing, but it is working"*: the title bar's look, for the full theme review

## 2026-10-27 — KognogOS stage 04 starts: the Rice review, Win alone, Quick Search, every job's choices
- [ ] **hypeForge's Sway as a package** (`hypeforge/sway-hypeforge/`): built with all 8 patches, passed in the VM, installed on his desktop 2026-12-25. Left: his new login (point 1 at the top; I check that `/proc/<pid>/exe` of Sway is `/opt/sway-hypeforge/bin/sway`), then publishing it in KognogOS's own package source (stage 05). Choices D-127, D-128, D-135

## 2026-10-20 — hypeForge: Phase 11 closed, one pop-up standard (D-116), Sway tells where the pointer is
- [ ] **The full theme review** (Javier: Mac OS 9 · macOS · COSMIC *"0/100"*): every style, pop-up, launcher and colour theme, one by one — a long road

## 2026-10-10 / 11 — hypeForge's look program: all six styles built
- [ ] **The frost** (#83): see-through, blurred bars on the SwayFX login, every style

## 2026-10-08 — six releases from Javier's runs inside hypeForge Settings
- [ ] Desktop entries in each AUR package (Ideas below) — still open; the four 10-08 releases did not add them

## Ideas
- [ ] **Desktop entries in every Forge app's package** (2026-10-06): none of the four AUR apps ships one — grubforge#37, alacrittyforge#18, bitlaforge#12, nogforge#16; hypeForge carries its own until then
- [ ] **fileForge** (Javier, 2026-10-06) — our own file manager, **later**: forgekit look, **full mouse support** (what superfile lacks for him), keyboard too. Replaces the mcForge question below.
- [ ] **mcForge?** (Javier, 2026-10-06) — Midnight Commander is free software (GPLv3, written in C, github.com/MidnightCommander/mc), so a fork is allowed, and GPLv3 matches ours. Honest size: ~300,000 lines of C, 30 years old — a fork means maintaining all of it. Lighter path that fits D-59: an **mcForge settings app** (look, editor, panels, keys) over the stock mc. Decide later.

## Sections
- **walletForge** — **born 2026-10-07** (D-1, D-2): our own secret store, replacing KDE's before KDE leaves; copies its entries; SSH keys + GPG in scope; not urgent — the login password already opens KDE's store through hypeForge's PAM handshake (#41) → [walletforge/TODO.md](walletforge/TODO.md)
- **sudoForge** — **1.0.1 released and installed 2026-10-07** (F-2 #37 closed: the first backup of `/etc/sudo.conf` is kept, this desktop's backup repaired; 38 tests), after 1.0.0 on 2026-10-06 (AUR `sudoforge`; closes hypeForge F-42/F-44); next: a sudoForge pinentry and the keyring → [sudoforge/TODO.md](sudoforge/TODO.md)
- **displayForge** — **1.0.1 released 2026-10-06** (Sway only, checked at launch); next: the 1.0.x tests, the KDE-login check → [displayforge/TODO.md](displayforge/TODO.md)
- **forgekit** — **0.9.0 released 2026-10-07** (the menu bar wraps on a narrow window, #40, Javier: URGENT; 110 tests), after 0.8.0 on 10-06 (the password's dots centred, #34); next: button labels "Words (k)", fold sudoForge's session agent back in → [forgekit/TODO.md](forgekit/TODO.md)
- **hypeForge** — the bar, launcher, sound / network / Bluetooth / USB done; the password pop-up done (sudoForge); next: printing, night light → [hypeforge/TODO.md](hypeforge/TODO.md)
