#!/usr/bin/env bash
# Javier's test of bitlaforge#115, #116 and #117, on a test copy, Wed 12/02/2026.
#
# Runs the test copy of bitlaForge (logs/test-copies/115-117/, the branch
# fix/bitlaforge-115-116-117 frozen at one commit) with:
#   * its own settings folder (logs/try-115-117/), so your real settings in
#     ~/.config/bitlaforge are never read or touched;
#   * a stand-in miner that mines nothing: it prints miner lines and, with
#     "stops", ends by itself after 8 seconds (for #116);
#   * a stand-in pool on this computer (127.0.0.1:23333) that only answers
#     (for #115). Nothing here contacts the internet: lottery odds are off.
#
#   bash scripts/try-115-117.sh          fresh settings, a miner that keeps going
#   bash scripts/try-115-117.sh stops    fresh settings, a miner that stops by itself
#   bash scripts/try-115-117.sh badpool  fresh settings with a pool that doesn't answer already saved (#115, F-1)
#   bash scripts/try-115-117.sh again    the settings from your last run, kept
# Logs to logs/try-115-117-<time>.log (what ran, and the settings file at the end).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
COPY="$HERE/logs/test-copies/115-117"
TRY="$HERE/logs/try-115-117"
mode="${1:-steady}"
mkdir -p "$HERE/logs"
log="$HERE/logs/try-115-117-$(date +%Y%m%d-%H%M%S).log"
ln -sfn "$(basename "$log")" "$HERE/logs/try-115-117-latest.log"
say() { echo "$*" | tee -a "$log"; }

[ -f "$COPY/bitlaforge/main.py" ] || { say "No test copy at $COPY: ask Claude to build it."; exit 1; }
say "bitlaForge test copy: $(cat "$COPY/COMMIT" 2>/dev/null || echo unknown) · mode: $mode · $(date '+%a %m/%d/%Y %I:%M %p')"

if [ "$mode" != "again" ]; then
    rm -rf "$TRY"
    mkdir -p "$TRY/cfg/bitlaforge" "$TRY/data" "$TRY/cache" "$TRY/bin"
    cat > "$TRY/cfg/bitlaforge/config.toml" <<'EOF'
# bitlaForge test settings (Javier's test, 12/02/2026): not your real ones
pool = "stratum+tcp://solo.ckpool.org:3333"
wallet = "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0"
threads = 2
odds = false
EOF
    [ "$mode" = "badpool" ] && sed -i 's|^pool = .*|pool = "stratum+tcp://127.0.0.1:1"|' "$TRY/cfg/bitlaforge/config.toml"
fi
mkdir -p "$TRY/bin"
stop_after=0
[ "$mode" = "stops" ] && stop_after=8
cat > "$TRY/bin/minerd" <<EOF
#!/usr/bin/env python3
# a stand-in miner: mines nothing, only prints a miner's lines
import sys, time
if "--version" in sys.argv:
    print("cpuminer 2.5.1 (stand-in, mines nothing)"); sys.exit(0)
w = lambda s: (sys.stderr.write(time.strftime("[%Y-%m-%d %H:%M:%S] ") + s + "\n"), sys.stderr.flush())
w("2 miner threads started, using 'sha256d' algorithm.")
w("Stratum difficulty set to 10000")
start = time.time()
while True:
    w("Total: 42000 khash/s")
    if $stop_after and time.time() - start > $stop_after:
        w("stand-in: stopping by itself now (exit code 1)"); sys.exit(1)
    time.sleep(1)
EOF
chmod +x "$TRY/bin/minerd"

# the stand-in pool: answers on 127.0.0.1:23333, then hangs up
python3 -c '
import socket
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 23333)); s.listen()
while True:
    c, _ = s.accept(); c.close()
' &
pool_pid=$!
trap 'kill "$pool_pid" 2>/dev/null || true' EXIT
say "stand-in pool answering on 127.0.0.1:23333 (process $pool_pid)"

set +e
XDG_CONFIG_HOME="$TRY/cfg" XDG_DATA_HOME="$TRY/data" XDG_CACHE_HOME="$TRY/cache" \
PATH="$TRY/bin:$PATH" PYTHONPATH="$COPY/forgekit" \
    python3 "$COPY/bitlaforge/main.py"
rc=$?
set -e
say "bitlaForge closed (exit $rc). Miners still running: $(ps -C minerd -o pid= | wc -l)"
say "---- the test settings file now ----"
cat "$TRY/cfg/bitlaforge/config.toml" >> "$log"
say "---- backups made: $(ls "$TRY/cfg/bitlaforge/backups" 2>/dev/null | grep -c "\.bak\.toml$") ----"
