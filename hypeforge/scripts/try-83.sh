#!/usr/bin/env bash
# Javier's test of forge-suite#83 (the frost), Wed 12/02/2026. Run it INSIDE your desktop.
#
#   bash try-83.sh         the test copy's bar, frosted if this is the SwayFX login ("hypeForge FX")
#   bash try-83.sh back    your installed bar again, and the frost file moved aside
#
# What it changes: writes ~/.config/hypeforge/theme/frost.css (a new file your installed hypeForge never
# reads) for the style and theme you have now, and restarts the bar from the test copy
# (~/Programs/test-copies/forge-suite-83, branch fix/83-frost). Your look is not re-applied, nothing else is
# written. "back" restarts the installed bar and moves frost.css into the test copy's logs/.
# Logs to the test copy's hypeforge/logs/try-83-latest.log.
set -uo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
LIVE_BAR="$HOME/Programs/forge-suite/hypeforge/applets/bar/hypeforge-bar"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
FROST="$CONF/hypeforge/theme/frost.css"
mode="${1:-frost}"
mkdir -p "$HERE/logs"
log="$HERE/logs/try-83-$(date +%Y%m%d-%H%M%S)-$mode.log"; ln -sfn "$(basename "$log")" "$HERE/logs/try-83-latest.log"
{
echo "hypeForge #83 test · mode: $mode · $(date '+%a %m/%d/%Y %I:%M %p') · test copy $(git -C "$HERE" rev-parse --short HEAD)"
if [ -z "${SWAYSOCK:-}" ]; then echo "Run this inside your desktop (a terminal on the screen), not over ssh."; exit 1; fi
if swaymsg -t get_version -r | grep -q sway_original_version; then login="SwayFX login"; else login="plain Sway"; fi
case "$mode" in
  frost)
    python3 - "$HERE" "$CONF" "$FROST" <<'PY' || exit 1
import importlib.machinery, importlib.util, sys, tomllib
from pathlib import Path
here, conf, frost = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
l = importlib.machinery.SourceFileLoader("ht", str(here / "applets/theme/hypeforge-theme"))
ht = importlib.util.module_from_spec(importlib.util.spec_from_loader("ht", l)); l.exec_module(ht)
st = tomllib.loads((conf / "hypeforge/theme/state.toml").read_text())
style, theme = st.get("style", "classic"), st.get("theme", "kognogos-mocha")
body = ht.frost_colors(ht.styles()[style], ht.themes()[theme])
frost.write_text(f"/* the frost (#83), written by the test copy for Javier's test: {style} · {theme} */\n{body}\n")
print(f"your look: {style} · {theme}")
print("frost: " + ("this style frosts its bar" if "@define-color" in body else "this style keeps its bar solid"))
PY
    python3 "$HERE/applets/bar/hypeforge-bar" start
    sleep 2
    sheet=$(tr '\0' ' ' < "/proc/$(python3 -c 'import json,os;print(json.load(open(os.environ.get("XDG_RUNTIME_DIR","/tmp")+"/hypeforge-bar/pids.json"))["pid"])')/cmdline" 2>/dev/null | grep -o '\-s [^ ]*' | cut -c4-)
    case "$sheet" in
      *style-fx.css) echo "$login: the bar is FROSTED (the test copy's bar)" ;;
      *) echo "$login: the bar stays SOLID (the test copy's bar)" ;;
    esac ;;
  back)
    [ -f "$FROST" ] && mv "$FROST" "$HERE/logs/frost.css.moved-$(date +%Y%m%d-%H%M%S)"
    python3 "$LIVE_BAR" start
    echo "$login: your installed bar is back; frost.css moved into the test copy's logs/" ;;
  *) echo "use: (nothing) or back"; exit 2 ;;
esac
} 2>&1 | tee "$log"
