# Forge Suite — the list

**Target: the first KognogOS release (v1.0, April 2027).** Each section keeps its own detailed list; this one tracks the suite. Updated after every step.

## 2026-12-13 — the hypeForge room review (Optimization's plan, Javier's yes)
- [ ] What "[n]ameKit" means, in the app-names rule **(waiting on Javier)**

## 2026-12-13 — slow Win / Win + Space pop-ups, and the mouse's screen (hypeForge #145)
- [ ] Pop-ups on the mouse's screen: parked (*"Leave it for now"*, 2026-12-15), #145 stays open for it. Starting the pop-ups at login: skipped for now, looked at again if Win still feels slow (Javier, 2026-12-15)

## 2026-12-10 — the bar's icons, one colour (hypeForge D-132)
- [ ] The tray's logos: one colour at his next login (not logged out since 12-08); his call on bringing back the CPU / temperature / disk warning colours

## 2026-12-08 — windowForge, a new Forge app (#141)
- [ ] Its page in hypeForge Settings + Help; the Windows drop-down leaves themeForge; then Javier's run on his desktop → 1.0.0 (windowforge/TODO.md)

## 2026-12-07 — floating windows by default (hypeForge D-130, themeForge D-14)
- [ ] **Javier's check on the desktop** (B1-B4, the bar button, the four snaps, Chrome's own buttons after a logout), then the README (already in main) **(waiting on Javier)**

## 2026-10-28 — Javier's tries: everything passed
- [ ] **His decisions, one at a time:** YouTube Music + Google Docs in the App Library · the Sway package's choices · the Rice's pieces 12, 3, 13

## 2026-10-27 — KognogOS stage 04 starts: the Rice review, Win alone, Quick Search, every job's choices
- [ ] **hypeForge's Sway as a package, a draft** (`sway-hypeforge/PKGBUILD`, built + benched, not installed): four choices for Javier in `hypeforge/docs/research/2026-10-27-sway-package.md`

## 2026-10-20 — hypeForge: Phase 11 closed, one pop-up standard (D-116), Sway tells where the pointer is
- [ ] **The full theme review** (Javier: Mac OS 9 · macOS · COSMIC *"0/100"*): every style, pop-up, launcher and colour theme, one by one — a long road

## 2026-10-17 — hypeForge: the system on the bar, our own tray polished, title bars, our own Sway build
- [ ] **Our own Sway build** (D-111): minimise / maximise / close buttons on the title bar (`hypeforge/sway-hypeforge/`: patch, `build.py`, update-safe login with fallback — his rule: a Sway update must never break the desktop); bench 22/22 — **next:** the test login entry (one sudo), his test, then the main login + a safe-mode entry

## 2026-10-10 / 11 — hypeForge's look program: all six styles built
- [ ] **The frost** (#83): see-through, blurred bars on the SwayFX login, every style

## 2026-10-09 — three new apps in a day, and every app says where it runs
- [ ] Section rows in the suite README for nightForge and defaultappsForge — at their releases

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

