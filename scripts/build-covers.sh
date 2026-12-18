#!/usr/bin/env bash

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLATES="$REPO/diagrams/covers/plates"
MASTERS="$REPO/diagrams/covers"
DATA="$REPO/website/src/data"

die() { echo "build-covers: $*" >&2; exit 1; }

ts_value() {
  local file="$1" key="$2" value
  value="$(grep -m1 -E "^[[:space:]]*(export const )?${key}[[:space:]]*[:=][[:space:]]*'" "$file" 2>/dev/null \
    | sed -E "s/^[^']*'//; s/'.*$//")"
  [ -n "$value" ] || die "could not read $key from $(basename "$file")"
  printf '%s' "$value"
}

BOOK_ONE_TITLE="$(ts_value "$DATA/book.ts" 'title')"
BOOK_ONE_SUBTITLE="$(ts_value "$DATA/book.ts" 'subtitle')"
BOOK_TWO_TITLE="$(ts_value "$DATA/bookChaptersTwo.ts" 'BOOK_TWO_TITLE')"
BOOK_TWO_SUBTITLE="$(ts_value "$DATA/bookChaptersTwo.ts" 'BOOK_TWO_SUBTITLE')"
BOOK_THREE_TITLE="$(ts_value "$DATA/bookChaptersThree.ts" 'BOOK_THREE_TITLE')"
BOOK_THREE_SUBTITLE="$(ts_value "$DATA/bookChaptersThree.ts" 'BOOK_THREE_SUBTITLE')"

book_row() {
  case "$1" in
    from-copilot-to-colleague)
      printf '%s\t%s\t%s\t%s\t%s' \
        "$BOOK_ONE_TITLE" "$BOOK_ONE_SUBTITLE" "$COVER_INK" "$COVER_SUB_INK" "$COVER_RULE" ;;
    the-model-layer-and-the-long-tail)
      printf '%s\t%s\t%s\t%s\t%s' \
        "$BOOK_TWO_TITLE" "$BOOK_TWO_SUBTITLE" "$COVER_INK" "$COVER_SUB_INK" "$COVER_RULE" ;;
    the-shape-of-the-work)
      printf '%s\t%s\t%s\t%s\t%s' \
        "$BOOK_THREE_TITLE" "$BOOK_THREE_SUBTITLE" "$COVER_INK" "$COVER_SUB_INK" "$COVER_RULE" ;;
    *) die "unknown cover slug: $1" ;;
  esac
}

COVER_INK="${COVER_INK:-#241c12}"
COVER_SUB_INK="${COVER_SUB_INK:-#6b5c45}"
COVER_RULE="${COVER_RULE:-#8a6a3a}"

SLUGS=(from-copilot-to-colleague the-model-layer-and-the-long-tail the-shape-of-the-work)
[ $# -gt 0 ] && SLUGS=("$@")

[ -d "$PLATES" ] || die "no plates directory at $PLATES"

for slug in "${SLUGS[@]}"; do
  plate="$PLATES/$slug.png"
  [ -f "$plate" ] || die "no plate for $slug at $plate"
  IFS=$'\t' read -r title subtitle ink sub_ink rule <<<"$(book_row "$slug")"
  "$REPO/scripts/compose-cover.sh" \
    --art "$plate" --out "$MASTERS/$slug.png" \
    --title "$title" --subtitle "$subtitle" \
    --ink "$ink" --sub-ink "$sub_ink" --rule "$rule"
done

echo
echo "masters written. deriving what the site serves:"
for slug in "${SLUGS[@]}"; do
  "$REPO/scripts/build-cover-derivatives.sh" "$slug"
done
