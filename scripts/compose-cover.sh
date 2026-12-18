#!/usr/bin/env bash

set -euo pipefail

MASTER_W=1696
MASTER_H=2528

DIDOT="/System/Library/Fonts/Supplemental/Didot.ttc"
SANS="Avenir-Light"

TITLE_TOP=230
TITLE_WIDTH=1380
SUB_GAP=70
SUB_WIDTH=1180
SUB_KERNING=11
RULE_Y=2214
RULE_WIDTH=460
BYLINE_BASE=2330

ART="" OUT="" TITLE="" SUBTITLE=""
AUTHOR="Timur Isachenko"
INK="#15100b"
SUB_INK="#5c5143"
RULE="#b08d4f"
TITLE_SIZE=150
SUB_SIZE=40

die() { echo "compose-cover: $*" >&2; exit 1; }

USAGE='Set the series type onto a text-free cover plate.

Usage:
  scripts/compose-cover.sh --art plate.png --out cover.png \
    --title "The Shape of the Work" \
    --subtitle "When Writing the Code Stops Being the Constraint"

Optional: --author, --ink, --sub-ink, --rule, --title-size, --sub-size.
Requires: magick (ImageMagick 7).'

while [ $# -gt 0 ]; do
  case "$1" in
    --art)        ART="$2"; shift 2 ;;
    --out)        OUT="$2"; shift 2 ;;
    --title)      TITLE="$2"; shift 2 ;;
    --subtitle)   SUBTITLE="$2"; shift 2 ;;
    --author)     AUTHOR="$2"; shift 2 ;;
    --ink)        INK="$2"; shift 2 ;;
    --sub-ink)    SUB_INK="$2"; shift 2 ;;
    --rule)       RULE="$2"; shift 2 ;;
    --title-size) TITLE_SIZE="$2"; shift 2 ;;
    --sub-size)   SUB_SIZE="$2"; shift 2 ;;
    -h|--help)    echo "$USAGE"; exit 0 ;;
    *)            die "unknown option: $1" ;;
  esac
done

[ -n "$ART" ] && [ -f "$ART" ] || die "--art must name an existing plate"
[ -n "$OUT" ] || die "--out is required"
[ -n "$TITLE" ] || die "--title is required"
[ -n "$SUBTITLE" ] || die "--subtitle is required"
command -v magick >/dev/null || die "magick is required (brew install imagemagick)"
[ -f "$DIDOT" ] || die "Didot is missing at $DIDOT"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

SUBTITLE_CAPS="$(printf '%s' "$SUBTITLE" | tr '[:lower:]' '[:upper:]')"

magick "$ART" -resize "${MASTER_W}x${MASTER_H}^" -gravity center \
  -extent "${MASTER_W}x${MASTER_H}" "$TMP/base.png"

magick -background none -fill "$INK" -font "$DIDOT" -pointsize "$TITLE_SIZE" \
  -size "${TITLE_WIDTH}x" -gravity center caption:"$TITLE" "$TMP/title.png"

magick -background none -fill "$SUB_INK" -font "$SANS" -pointsize "$SUB_SIZE" \
  -kerning "$SUB_KERNING" -interline-spacing 18 \
  -size "${SUB_WIDTH}x" -gravity center caption:"$SUBTITLE_CAPS" "$TMP/sub.png"

magick -background none -fill "$INK" -font "$DIDOT" -pointsize 64 \
  -gravity center label:"$AUTHOR" "$TMP/byline.png"

TITLE_H="$(magick identify -format '%h' "$TMP/title.png")"
SUB_Y=$((TITLE_TOP + TITLE_H + SUB_GAP))

RULE_X1=$(( (MASTER_W - RULE_WIDTH) / 2 ))
RULE_X2=$(( RULE_X1 + RULE_WIDTH ))

magick "$TMP/base.png" \
  "$TMP/title.png"  -gravity north -geometry "+0+${TITLE_TOP}" -composite \
  "$TMP/sub.png"    -gravity north -geometry "+0+${SUB_Y}"     -composite \
  -stroke "$RULE" -strokewidth 2 \
  -draw "line $RULE_X1,$RULE_Y $RULE_X2,$RULE_Y" -stroke none \
  "$TMP/byline.png" -gravity north -geometry "+0+${BYLINE_BASE}" -composite \
  -strip -define png:exclude-chunk=time,date "$OUT"

printf '%-46s %s  title %spt, subtitle %spt\n' \
  "$(basename "$OUT")" "$(magick identify -format '%wx%h' "$OUT")" \
  "$TITLE_SIZE" "$SUB_SIZE"
