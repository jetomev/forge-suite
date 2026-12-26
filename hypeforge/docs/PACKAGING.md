# hypeForge — what the package needs

*Measured from the code on 2026-10-11 (Javier: "check all Forge Suite apps for all dependencies needed to build and
run them"), with the Forge Suite's audit, `forge-suite/scripts/needs-audit.py`, and proven by building the
AUR recipe in a clean Arch system (devtools' `makechrootpkg`, tests included). `tests/test_needs.py` reads every import and fails when one isn't listed here, so this page can't fall behind the code.
Arch's `base` packages (bash, coreutils, glibc, sed, grep, util-linux, systemd…) are on every Arch install and
aren't listed.*

## Needs (the recipe's `depends`)

| Package | What uses it | Module / program |
|---|---|---|
| python | the applets | — |
| sway | the desktop itself (swaymsg, swaynag) | (programs) |
| swaybg | the wallpaper on screen | (Sway's output bg) |
| waybar | the bar | (program) |
| mako | notifications (makoctl) | (programs) |
| fuzzel | the launcher and the lists | (program) |
| gtklock | the lock screen | (program) |
| swayidle | locking when idle | (program) |
| python-gobject | the pop-up panels; the tray (D-Bus through Gio: the watcher, the menus) | gi |
| gtk3 | the pop-up panels | gi: Gtk 3.0, Gdk 3.0 |
| gtk-layer-shell | the panels sit on the desktop's layers | gi: GtkLayerShell 0.1 |
| python-cairo | the system pop-ups' graphs and bars (views/system.py, 2026-10-17) | cairo |
| gdk-pixbuf2 | the tray reads an app's icon to repaint it in the style's colour (applets/tray/hftint.py, 2026-10-17) | gi: GdkPixbuf 2.0 |
| librsvg | the same, for icons drawn as SVG (most panel icons) | (GdkPixbuf's SVG loader) |
| python-textual | Help & Keys, hypeForge Settings | textual |
| python-rich | the same | rich |
| python-forgekit | the same | forgekit |
| python-pillow | the look command: wallpapers, the lock picture; the tray's repainted icons | PIL |
| python-numpy | the wallpaper drawings (applets/theme/wallpaper-generate.py) | numpy |
| adw-gtk-theme | the GTK theme every look builds on (F-70) | — |
| wl-clipboard | the clipboard (wl-copy, wl-paste) | (programs) |
| cliphist | clipboard history | (program) |
| grim | screenshots | (program) |
| slurp | picking an area for a screenshot | (program) |
| swappy | editing a screenshot | (program) |
| libnotify | messages from the applets, and the watcher's crash notice (#54) (notify-send) | (program) |
| networkmanager | network (nmcli) | (program) |
| networkmanager-dmenu | the network list | (program) |
| wireplumber | volume (wpctl) | (program) |
| fd | the Quick Search's files, by name (D-124) | (program) |
| pipewire-audio | the volume's chime (pw-play) | (program) |
| sound-theme-freedesktop | the volume's chime (`audio-volume-change.oga`) | (sound) |
| libpulse | volume keys (pactl) | (program) |
| bluez-utils | Bluetooth (bluetoothctl) | (program) |
| udisks2 | USB drives (udisksctl) | (program) |
| util-linux | `flock`, the bar pieces' one-answer-for-every-screen (applets/common/hfpiece) — in base | (program) |
| udiskie | mounting drives at login | (program) |
| cups | printers (ipptool — the state in 5 ms, D-113 — lpstat, cancel) | (programs) |
| playerctl | the media keys | (program) |
| xdg-user-dirs | where screenshots go | (program xdg-user-dir) |
| xdg-utils | default apps (xdg-mime) | (program) |
| alacritty | the terminal | (program) |
| thunar | the file manager | (program) |
| wiremix | the sound list, from the bar | (program) |
| bluetui | the Bluetooth list, from the bar | (program) |
| papirus-icon-theme | the panels' one-colour icons | (icons) |
| noto-fonts | the look's text font, Noto Sans | (font) |
| ttf-jetbrains-mono-nerd | the bar's icons and the terminal | (font) |
| nightforge | the night light (its code is imported by the moon) | nightforge |
| windowforge | Settings → Windows (floating or tiling, where windows go) | (program) |
| sudoforge | password boxes | (program) |
| nog | packages | (program) |

## Optional (`optdepends`)

| Package | What uses it | Module / program |
|---|---|---|
| glib2 | telling GTK apps the new look (gsettings) | (program gsettings) |
| nvidia-utils | the bar's graphics-card piece and pop-up on an NVIDIA card (nvidia-smi; AMD cards are read from their own files, no program) | (program) |
| btop | "Every program" in the processor and memory pop-ups, and their right click | (program) |
| wlsunset | the night light without nightForge | (program) |
| ddcutil | the brightness keys on desktop monitors (DDC/CI, displayForge's channel; #94) | (program) |
| brightnessctl | the brightness keys on a laptop's screen (a backlight in /sys/class/backlight; #94) — optional on a desktop | (program) |
| kwallet-pam | `/usr/lib/pam_kwallet_init`, run at login: KDE's saved-passwords store opens with the login password, no window (#39, #41) — until walletForge | (file, not on PATH) |

## To build hypeForge's own Sway (`sway-hypeforge/build.py`, D-111) — optional

| Package | What uses it |
|---|---|
| meson, ninja, gcc, pkgconf | building Sway |
| wlroots0.20 (the system Sway's), wayland-protocols, libinput, json-c, pango, cairo, gdk-pixbuf2, libxkbcommon, pcre2 | Sway's own build needs (the system's Sway already pulls them in, headers included) |
| curl, gnupg, patch | the download, its signature check, our patch |

## The recipe (KognogOS #13, 2026-12-26)

`packaging/PKGBUILD`, built with `scripts/test-package.sh hypeforge <folder>` from the last commit. No release and
nothing on the AUR yet: it exists for KognogOS's Sway disc.

- **Where it goes:** `/usr/share/hypeforge`, the place themeForge and windowForge already look in. A few commands are
  linked into `/usr/bin` because other programs call them by name.
- **`packaging/stage.py`** copies what a computer needs and rewrites what belongs to the test desktop (paths, its
  screens, its keyboard, its place on the map, its own web apps). Each rewrite must find its line and the result is
  searched afterwards, so a change here that would leak into the package stops the build.
- **A new home** is filled by `sway-hypeforge/hypeforge-first-login`, run by `hypeforge-session` before Sway: the
  applets' settings with the connected screens, the keyboard chosen at installation, the look (the Linux Rice, D-78).
  A home that has `~/.config/sway/config` is never touched.
- **Menu entries** for displayForge, nightForge and workspaceForge come with this package, because theirs bring none.
  The day one does, it leaves `OWN_ENTRIES` in `stage.py` (two packages can't own one file).

## Found by the audit

- ~~brightnessctl isn't installed, but Sway's config binds the brightness keys to it~~ — **done 2026-10-13 (#94, D-99):** the keys run `applets/brightness/hypeforge-brightness`, which uses the backlight when there is one (brightnessctl) and the monitors' own control when there isn't (ddcutil), both listed above.
- ~~pam_kwallet_init isn't on this system~~ — **the audit was wrong (#95):** it is there, `/usr/lib/pam_kwallet_init` from kwallet-pam 6.7.5, and the login's PAM (`/etc/pam.d/sddm`) starts the store for it; the audit looked it up on PATH, where /usr/lib never is. The line works, and it is what keeps the KDE password window away (#41). Listed above as a need, until walletForge.
- ~~**The wallpaper generator lives in docs/**~~ — **done 2026-10-17:** it is `applets/theme/wallpaper-generate.py`, beside the look command that runs it; its research sample set still goes to `docs/research/look-2026-10/wallpapers/samples/`.
