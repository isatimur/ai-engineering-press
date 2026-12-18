#!/usr/bin/env bash

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MASTERS="$REPO/diagrams/covers"
SERVED="$REPO/website/public/covers"

USAGE='Build the three served files for one book cover from its master.

  diagrams/covers/<slug>.png                master, 1696x2528, committed
  website/public/covers/<slug>.png          1024x1536, quantised
  website/public/covers/<slug>.webp         1024x1536
  website/public/covers/<slug>-600w.webp    600x900, what the pages load

Usage:
  scripts/build-cover-derivatives.sh the-shape-of-the-work
  scripts/build-cover-derivatives.sh --all

Requires: magick (ImageMagick 7) with WebP support.'

command -v magick >/dev/null || { echo "magick is required (brew install imagemagick)" >&2; exit 1; }
magick -list format | grep -q '^ *WEBP' || {
  echo "this ImageMagick has no WebP delegate; two of the three outputs would fail" >&2
  exit 1
}

build_one() {
  local slug="$1"
  local master="$MASTERS/$slug.png"
  [ -f "$master" ] || { echo "no master: $master" >&2; return 1; }

  mkdir -p "$SERVED"
  local png_opts=(-strip -define png:exclude-chunk=time,date)
  magick "$master" -resize 1024x1536 -colors 256 "${png_opts[@]}" "$SERVED/$slug.png"
  magick "$master" -resize 1024x1536 -strip "$SERVED/$slug.webp"
  magick "$master" -resize 600x900 -strip "$SERVED/$slug-600w.webp"

  printf '%-36s ' "$slug"
  du -h "$SERVED/$slug.png" "$SERVED/$slug.webp" "$SERVED/$slug-600w.webp" \
    | awk '{printf "%s %s  ", $1, substr($2, match($2, /[^\/]*$/))}'
  echo
}

if [ "${1:-}" = "--all" ]; then
  found=0
  for master in "$MASTERS"/*.png; do
    [ -e "$master" ] || continue
    slug="$(basename "$master" .png)"
    case "$slug" in
      *-alt-*) continue ;;
    esac
    build_one "$slug"
    found=$((found + 1))
  done
  [ "$found" -gt 0 ] || { echo "no masters in $MASTERS" >&2; exit 1; }
elif [ -n "${1:-}" ]; then
  build_one "$1"
else
  echo "$USAGE"
  exit 2
fi
