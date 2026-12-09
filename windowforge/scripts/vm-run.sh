#!/usr/bin/env bash
# windowForge's live run on the test VM (kognog-hypeforge). Never Javier's desktop.
#
#   windowforge/scripts/vm-run.sh
#
#   0. a snapshot `before-windowforge` (the way back: snapshot-revert to it), then the VM starts
#   1. our Sway with patch 7 (double click) copied in over the VM's /opt one (old kept as sway.before-p7);
#      the branch's config has the double-click line, which an older Sway shows as an error bar
#   2. hypeForge's own prep (hypeforge/scripts/vm-prep-window-mode.sh): this branch's source, configs, the login
#   3. windowForge's live checks inside the VM (scripts/vm-live-checks.py)
# Logs to windowforge/logs/vm-run-<time>.log (+ -latest). The VM is left running for a look; it is shut off
# with `virsh -c qemu:///system shutdown kognog-hypeforge`.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO="$(cd .. && pwd)"
mkdir -p logs
log="$PWD/logs/vm-run-$(date +%Y%m%d-%H%M%S).log"
ln -sfn "$(basename "$log")" logs/vm-run-latest.log
exec > >(tee "$log") 2>&1
VM=kognog-hypeforge
V="virsh -c qemu:///system"
NOG=~/Programs/nog/scripts
H=/home/javier
X() { "$NOG/vm-exec.py" --timeout "${T:-900}" -- "$@"; }
J() { X "runuser -u javier -- env HOME=$H XDG_RUNTIME_DIR=/run/user/1000 bash -lc $(printf %q "$1")"; }

echo "== $(date '+%F %T') · 0 · snapshot and start"
if ! $V snapshot-info "$VM" before-windowforge >/dev/null 2>&1; then
    [ "$($V domstate "$VM")" = "shut off" ] || { echo "the VM is running: shut it off first (no snapshot taken)"; exit 1; }
    $V snapshot-create-as "$VM" before-windowforge "before windowForge's live run, $(date '+%F %T')" >/dev/null
    echo "snapshot before-windowforge taken"
fi
[ "$($V domstate "$VM")" = "running" ] || $V start "$VM"
for i in $(seq 1 60); do $V qemu-agent-command "$VM" '{"execute":"guest-ping"}' >/dev/null 2>&1 && break; sleep 3; done
$V qemu-agent-command "$VM" '{"execute":"guest-ping"}' >/dev/null || { echo "the VM's agent never answered: stop"; exit 1; }
echo "the VM answers"
sleep 20

echo "== 1 · our Sway with patch 7 into /opt"
"$NOG/vm-put.py" --mode 755 ~/.local/opt/sway-hypeforge/1.12/bin/sway /tmp/sway-p7
X 'set -e; cd /opt/sway-hypeforge/bin; [ -e sway.before-p7 ] || cp -a sway sway.before-p7; install -m 755 /tmp/sway-p7 sway; ls -la; strings sway | grep -c titlebar_double_click'
X 'pacman -Q python-textual foot 2>&1 || true'

echo "== 2 · hypeForge's prep from this branch ($(git -C "$REPO" rev-parse --short HEAD))"
bash "$REPO/hypeforge/scripts/vm-prep-window-mode.sh" | tail -25

echo "== 3 · windowForge's live checks inside the VM"
J 'export SWAYSOCK=$(ls /run/user/1000/sway-ipc.*.sock | head -1) WAYLAND_DISPLAY=wayland-1; swaymsg -t get_version | head -3; python3 ~/Programs/forge-suite/windowforge/scripts/vm-live-checks.py' || true
echo "== $(date '+%F %T')"
grep -q "^RESULT: \([0-9]*\)/\1 passed" "$log" && echo OK || echo "NOT OK: see the FAIL lines above"
