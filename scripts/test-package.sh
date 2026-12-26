#!/usr/bin/env bash
# Forge Suite · a package of an app that has no release yet, from this checkout's last commit (KognogOS's test discs).
#   scripts/test-package.sh <app> <folder>     builds <app>/packaging/PKGBUILD; the package lands in <folder>
# Installs nothing, publishes nothing. Its work folder is made fresh and removed at the end.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
app=${1:?which app}; out=${2:?a folder for the package}
recipe="$REPO/$app/packaging/PKGBUILD"
[ -f "$recipe" ] || { echo "no recipe: $recipe"; exit 1; }
[ -z "$(git -C "$REPO" status --porcelain -- "$app")" ] || { echo "commit $app first: the package is made from the last commit"; exit 1; }
mkdir -p "$out"; out=$(cd "$out" && pwd)
ver=$(. "$recipe"; echo "$pkgver")
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
git -C "$REPO" archive --prefix="$app-$ver/" "HEAD:$app" | gzip -n > "$work/$app-$ver.tar.gz"
cp "$recipe" "$work/"
cd "$work"
# -d: what it needs at run time is the disc's business, not this computer's
PKGDEST="$out" SRCDEST="$work" BUILDDIR="$work" makepkg -d --noconfirm --nosign
