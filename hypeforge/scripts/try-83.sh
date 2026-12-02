#!/usr/bin/env bash
# Javier's test of forge-suite#83 (the frost), Wed 12/02/2026: pictures, since the FX login is off the
# login screen (D-114). Each line starts a hidden SwayFX screen (nothing on your real screens changes),
# puts a style's bar on it, photographs it and opens the picture in imv (Q closes it).
#
#   bash try-83.sh old     today's bar (main), on SwayFX: solid
#   bash try-83.sh new     the test copy's bar (branch fix/83-frost), on SwayFX: frosted
#   bash try-83.sh plain   the test copy's bar on plain Sway: solid, as always
# A style and theme may follow (default: macos light-gray, where the frost is easiest to see).
# Logs to the test copy's hypeforge/logs/try-83-latest.log; pictures in hypeforge/logs/.
set -uo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
mode="${1:-new}"; style="${2:-macos}"; theme="${3:-light-gray}"
mkdir -p "$HERE/logs"
log="$HERE/logs/try-83-$(date +%Y%m%d-%H%M%S)-$mode.log"; ln -sfn "$(basename "$log")" "$HERE/logs/try-83-latest.log"
pic="$HERE/logs/try-83-$mode-$style-$theme.png"
{
echo "hypeForge #83 test · mode: $mode · $style · $theme · $(date '+%a %m/%d/%Y %I:%M %p') · test copy $(git -C "$HERE" rev-parse --short HEAD)"
case "$mode" in
  old)   # today's code from main, with only the picture tool taken from the test copy (main's has no --fx)
         old=$(mktemp -d); git -C "$HERE/.." archive main hypeforge | tar -x -C "$old"
         cp "$HERE/scripts/style-preview.py" "$old/hypeforge/scripts/"
         python3 "$old/hypeforge/scripts/style-preview.py" --style "$style" --theme "$theme" --fx --scale 0.5 --out "$pic" >/dev/null 2>&1
         rm -rf "$old" ;;
  new)   python3 "$HERE/scripts/style-preview.py" --style "$style" --theme "$theme" --fx --scale 0.5 --out "$pic" >/dev/null 2>&1 ;;
  plain) python3 "$HERE/scripts/style-preview.py" --style "$style" --theme "$theme" --scale 0.5 --out "$pic" >/dev/null 2>&1 ;;
  *) echo "use: old, new or plain"; exit 2 ;;
esac
[ -s "$pic" ] || { echo "no picture was made: ask Claude (the preview's log is in /tmp/hfsty.*)"; exit 1; }
echo "picture: $pic"
} 2>&1 | tee "$log"
[ -s "$pic" ] && [ -z "${TRY83_NO_VIEW:-}" ] && setsid -f imv "$pic" </dev/null >/dev/null 2>&1
exit 0
