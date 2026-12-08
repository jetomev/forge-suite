#!/usr/bin/env bash
# Make the KognogOS test VM (kognog-hypeforge) a hypeForge desktop for Javier's test of the window mode
# (D-130, floating or tiling) and themeForge's Windows drop-down (D-14). The VM must be running, with
# the snapshot `window-mode-before` taken first (the way back: snapshot-revert to it).
#
#   hypeforge/scripts/vm-prep-window-mode.sh
#
# What it does in the VM (only there; this desktop is not touched):
#   1. the hypeForge packages the VM lacks, through nog (as javier)
#   2. this branch's forge-suite source in ~/Programs/forge-suite (the old copy moved aside)
#   3. hypeForge's Sway config, its applets' settings (one screen: Virtual-1), the look Windows 11 · Dark Gray
#      written through hypeForge's own `hypeforge-theme look`; no window mode file, so it starts on the default
#   4. a "Sway (hypeForge)" login entry and a test-only automatic login into it, then the login restarts
#   5. checks: Sway, the bar, the Window mode watcher running, and the mode it reads
# Logs to hypeforge/logs/vm-prep-window-mode-<time>.log (+ -latest); the last line says OK.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO="$(cd .. && pwd)"
mkdir -p logs
log="logs/vm-prep-window-mode-$(date +%Y%m%d-%H%M%S).log"
ln -sfn "$(basename "$log")" logs/vm-prep-window-mode-latest.log
exec > >(tee "$log") 2>&1
VM=kognog-hypeforge
NOG=~/Programs/nog/scripts
H=/home/javier
X() { "$NOG/vm-exec.py" --timeout "${T:-900}" -- "$@"; }
J() { X "runuser -u javier -- env HOME=$H XDG_RUNTIME_DIR=/run/user/1000 bash -lc $(printf %q "$1")"; }

echo "== $(date '+%F %T') · the VM is up, the way back is there"
virsh -c qemu:///system snapshot-info "$VM" window-mode-before | grep -E '^(Name|Creation)' || { echo "no window-mode-before snapshot: stop"; exit 1; }
virsh -c qemu:///system qemu-agent-command "$VM" '{"execute":"guest-ping"}' >/dev/null || { echo "the VM's agent doesn't answer: stop"; exit 1; }

echo "== 1 · packages through nog (waybar = the bar, mako = the pop-up messages, the rest round out the desktop)"
J 'nog install --yes waybar mako fuzzel swayidle cliphist swappy thunar gtklock 2>&1 | tail -15; pacman -Q waybar mako fuzzel swayidle cliphist swappy thunar gtklock'

echo "== 2 · this branch's source ($(git -C "$REPO" rev-parse --short HEAD), $(git -C "$REPO" branch --show-current))"
tmp="$(mktemp -d)"
git -C "$REPO" archive --format=tar.gz -o "$tmp/forge-suite.tar.gz" HEAD
"$NOG/vm-put.py" --mode 644 "$tmp/forge-suite.tar.gz" /tmp/forge-suite.tar.gz
rm -rf "$tmp"
J 'cd ~/Programs && { [ -e forge-suite ] && mv forge-suite "forge-suite.before-window-mode-$(date +%Y%m%d-%H%M%S)" || true; } && mkdir forge-suite && tar xzf /tmp/forge-suite.tar.gz -C forge-suite && ls forge-suite | tr "\n" " "; echo; ls forge-suite/hypeforge/applets/layout'

echo "== 3 · hypeForge's Sway config, its applets' settings, the look"
J 'set -e
cd ~/.config/sway && { [ -e config ] && mv config "config.before-window-mode" || true; }
cp ~/Programs/forge-suite/hypeforge/sway/config ~/.config/sway/config
cp ~/Programs/forge-suite/hypeforge/sway/config-buttons ~/.config/sway/config-buttons
[ -e ~/.config/sway/outputs ] || : > ~/.config/sway/outputs
mkdir -p ~/.config/hypeforge/applets
for f in ~/Programs/forge-suite/hypeforge/applets/*/*.toml; do cp -n "$f" ~/.config/hypeforge/applets/; done
# one screen in the VM: Placement fills it the way it fills screen 1 on the desktop
python3 - <<EOF
from pathlib import Path
p = Path.home() / ".config/hypeforge/applets/placement.toml"
t = p.read_text().replace(chr(34)+"DP-3"+chr(34)+", "+chr(34)+"DP-2"+chr(34)+", "+chr(34)+"DP-1"+chr(34), chr(34)+"Virtual-1"+chr(34))
import re
t = re.sub(r"(?ms)^order = \[.*?^\]", "order = [\n  { screen = 1, spot = \"fill\" },\n  { screen = 1, spot = \"right\" },\n  { screen = 1, spot = \"under-right\" },\n]", t)
p.write_text(t)
EOF
grep -E "^(enabled|screens)" ~/.config/hypeforge/applets/placement.toml
rm -f ~/.config/hypeforge/applets/layout.toml      # no choice yet: hypeForge starts on its default
cat > ~/.config/hypeforge/look.toml <<EOF
theme = "windows-11"
colors = "dark-gray"
EOF
~/Programs/forge-suite/hypeforge/applets/theme/hypeforge-theme look 2>&1 | tail -6
ls ~/.config/sway/waybar ~/.config/hypeforge/theme | tr "\n" " "; echo'

echo "== 4 · a Sway (hypeForge) login, and a test-only automatic login into it"
X "cat > /usr/share/kognog/sessions/sway-hypeforge.desktop <<'EOF'
[Desktop Entry]
Name=Sway (hypeForge)
Comment=hypeForge on Sway, from ~/Programs/forge-suite (window mode test, 2026-12-07)
Exec=$H/Programs/forge-suite/hypeforge/sway-hypeforge/hypeforge-session
Type=Application
DesktopNames=sway;wlroots
EOF
cat > /etc/sddm.conf.d/zz-window-mode-test.conf <<'EOF'
# test-only (2026-12-07, hypeForge D-130): log javier straight into Sway (hypeForge). The VM's snapshot
# window-mode-before has none of this.
[Autologin]
User=javier
Session=sway-hypeforge.desktop
Relogin=true
EOF
systemctl restart sddm && echo 'login restarted'"

echo "== 5 · checks, after the login settles"
sleep 45
J 'pgrep -a sway | head -3; echo "bars: $(pgrep -c -x waybar || true)"
export SWAYSOCK=$(ls /run/user/1000/sway-ipc.*.sock 2>/dev/null | head -1)
echo "sway socket: ${SWAYSOCK:-none}"
pgrep -af "hypeforge-layout watch" | grep -v pgrep | head -2
echo "window mode: $(~/Programs/forge-suite/hypeforge/applets/layout/hypeforge-layout status)"
~/Programs/forge-suite/hypeforge/applets/layout/hypeforge-layout bar
tail -5 ~/.local/state/hypeforge/logs/layout.log 2>/dev/null || true'
echo "== $(date '+%F %T')"
echo OK
