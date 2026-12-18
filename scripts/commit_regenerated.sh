#!/usr/bin/env bash

set -euo pipefail

MESSAGE=""
REGEN=""
FILES=()
MAX_ATTEMPTS="${COMMIT_REGEN_MAX_ATTEMPTS:-5}"
BACKOFF="${COMMIT_REGEN_BACKOFF:-3}"
BRANCH="${COMMIT_REGEN_BRANCH:-main}"

USAGE='Commit and push regenerated artefacts, surviving a race with another job.

Usage:
  scripts/commit_regenerated.sh \
    --message "chore(stats): regenerate ..." \
    --regen   "python 99_Meta/scripts/build_stats.py" \
    -- STATS.md stats.json website/src/data/stats.json

Exit 0 and print "pushed=false" when there was nothing to commit.
Exit 0 and print "pushed=true" when a commit landed on the remote.
Exit 1 when the push could not be landed.

When GITHUB_OUTPUT is set, pushed=true|false is also written there so a
workflow can gate a follow-up step on whether anything actually changed.'

while [ $# -gt 0 ]; do
  case "$1" in
    --message) MESSAGE="$2"; shift 2 ;;
    --regen)   REGEN="$2";   shift 2 ;;
    --)        shift; FILES=("$@"); break ;;
    -h|--help) echo "$USAGE"; exit 0 ;;
    *) echo "unknown flag: $1" >&2; exit 2 ;;
  esac
done

[ -n "$MESSAGE" ] || { echo "--message is required" >&2; exit 2; }
[ -n "$REGEN" ]   || { echo "--regen is required" >&2; exit 2; }
[ ${#FILES[@]} -gt 0 ] || { echo "at least one file is required after --" >&2; exit 2; }

emit_pushed() {
  echo "pushed=$1"
  if [ -n "${GITHUB_OUTPUT:-}" ]; then
    echo "pushed=$1" >> "$GITHUB_OUTPUT"
  fi
}

has_changes() {
  ! git diff --quiet -- "${FILES[@]}"
}

commit_files() {
  git add -- "${FILES[@]}"
  git commit -q -m "$MESSAGE"
}

if ! has_changes; then
  echo "No changes in ${FILES[*]} — skipping commit"
  emit_pushed false
  exit 0
fi

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
commit_files

for attempt in $(seq 1 "$MAX_ATTEMPTS"); do
  if git push origin "HEAD:${BRANCH}" 2>&1; then
    echo "Pushed on attempt ${attempt}."
    emit_pushed true
    exit 0
  fi

  if [ "$attempt" -eq "$MAX_ATTEMPTS" ]; then
    echo "::error::Could not land regenerated files after ${attempt} attempts."
    exit 1
  fi

  echo "Push rejected (attempt ${attempt}/${MAX_ATTEMPTS}) — ${BRANCH} moved."
  echo "Discarding this run's output and regenerating against the new tip."
  if [ "$BACKOFF" -gt 0 ]; then
    sleep $((attempt * BACKOFF))
  fi

  git fetch --quiet origin "$BRANCH"
  git reset --hard --quiet "origin/${BRANCH}"

  if ! eval "$REGEN"; then
    echo "::error::Regeneration command failed on attempt ${attempt}: ${REGEN}"
    exit 1
  fi

  if ! has_changes; then
    echo "New tip of ${BRANCH} already matches the generator — nothing to push."
    emit_pushed false
    exit 0
  fi

  commit_files
done
