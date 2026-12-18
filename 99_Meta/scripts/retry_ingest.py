#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "99_Meta" / "scripts"
STATE = ROOT / "99_Meta" / ".ingest-backoff.json"
BASE_WAIT_H, MAX_WAIT_H = 3, 24

PACING = {
    "INGEST_SLEEP_REQUESTS": "8",
    "INGEST_SLEEP_SUBTITLES": "15",
    "INGEST_ATTEMPTS": "3",
    "INGEST_AUDIO_FALLBACK": "1",
}


def notes_in_other_refs() -> dict[str, str]:
    refs = subprocess.run(["git", "for-each-ref", "--format=%(refname)",
                           "refs/heads", "refs/remotes"],
                          cwd=ROOT, capture_output=True, text=True)
    if refs.returncode != 0:
        return {}
    found: dict[str, str] = {}
    for ref in refs.stdout.split():
        tree = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, "--", "01_Videos/"],
                              cwd=ROOT, capture_output=True, text=True)
        if tree.returncode != 0:
            continue
        for path in tree.stdout.splitlines():
            if m := re.search(r"/\d+-([A-Za-z0-9_-]{11})-", path):
                found.setdefault(m.group(1), ref)
    return found


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except (OSError, json.JSONDecodeError):
        return {"next_run_after": 0, "wait_hours": BASE_WAIT_H}


def save_state(state: dict) -> None:
    STATE.write_text(json.dumps(state))


def first_json(text: str) -> dict:
    return json.loads(text[text.index("{"):])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", type=int, default=8)
    ap.add_argument("--force", action="store_true", help="ignore the back-off timer")
    args = ap.parse_args()

    state = load_state()
    if not args.force and time.time() < state["next_run_after"]:
        wait_left = (state["next_run_after"] - time.time()) / 3600
        print(f"[retry] backing off, {wait_left:.1f}h left")
        return 0

    dry = subprocess.run([sys.executable, str(SCRIPTS / "update_ai_engineer_channel.py"), "--dry-run"],
                         cwd=ROOT, capture_output=True, text=True)
    if dry.returncode != 0:
        print(f"[retry] inventory failed: {dry.stderr.strip()[:300]}")
        return 1
    report = first_json(dry.stdout)
    if report["status"] == "up_to_date":
        print("[retry] up to date, nothing missing")
        save_state({"next_run_after": 0, "wait_hours": BASE_WAIT_H})
        return 0

    rows = [json.loads(line) for line in Path(report["missing_inventory"]).read_text().splitlines() if line.strip()]

    elsewhere = notes_in_other_refs()
    kept = []
    for row in rows:
        if ref := elsewhere.get(row.get("id")):
            print(f"[retry] skip {row['id']}: already has a note on {ref}")
        else:
            kept.append(row)
    if len(kept) != len(rows):
        print(f"[retry] {len(rows) - len(kept)} of {len(rows)} missing talk(s) already noted "
              "on another ref; merge it to stop them looking missing")
        rows = kept
    if not rows:
        print("[retry] every missing talk already has a note elsewhere; nothing to fetch")
        return 0

    chunk = rows[: args.chunk]
    chunk_path = Path("/tmp/ai-engineer-missing-chunk.jsonl")
    chunk_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in chunk))
    first, last = int(chunk[0]["playlist_index"]), int(chunk[-1]["playlist_index"])
    print(f"[retry] {len(rows)} missing; ingesting {len(chunk)} (#{first}-#{last})")

    ingest = subprocess.run(
        [str(SCRIPTS / "ingest_ai_engineer_videos.py"), "--inventory", str(chunk_path),
         "--limit", str(len(chunk)), "--offset", "0", "--batch-name", f"recent-{first:03d}-{last:03d}"],
        cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, **PACING))
    print(ingest.stdout[-1500:])
    if ingest.returncode != 0:
        print(f"[retry] ingest failed: {ingest.stderr.strip()[:300]}")
        return 1
    done = first_json(ingest.stdout).get("ingested", 0)

    if done:
        subprocess.run([str(SCRIPTS / "build_book_synthesis.py")], cwd=ROOT, capture_output=True, text=True)
        save_state({"next_run_after": 0, "wait_hours": BASE_WAIT_H})
        print(f"[retry] ingested {done}; {len(rows) - done} still missing")
        health = subprocess.run([sys.executable, str(SCRIPTS / "corpus_health.py")],
                                cwd=ROOT, capture_output=True, text=True)
        if health.returncode != 0:
            print("[retry] FAIL corpus_health rejected the corpus after this run:")
            print(health.stdout[-1200:])
    else:
        wait = min(MAX_WAIT_H, state["wait_hours"] * 2 if state["next_run_after"] else BASE_WAIT_H)
        save_state({"next_run_after": time.time() + wait * 3600, "wait_hours": wait})
        print(f"[retry] nothing ingested (rate limited); backing off {wait}h")
    return 0


if __name__ == "__main__":
    sys.exit(main())
