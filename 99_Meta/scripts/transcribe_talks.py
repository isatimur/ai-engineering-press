#!/usr/bin/env python3
from __future__ import annotations

import argparse
import difflib
import fcntl
import json
import re
import shutil
import sys
import tempfile
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "anchor"))
import ingest_ai_engineer_videos as ing  # noqa: E402
import speech_to_text  # noqa: E402
from build_evidence import ANCHOR  # noqa: E402
from vtt import load_word_stream, spoken_track  # noqa: E402

LEDGERS = "claims*/Claims Ledger.md"
LOCK = Path(tempfile.gettempdir()) / "transcribe-talks.lock"
MAX_ATTEMPTS = 3
MIN_COVERAGE = 0.85
MIN_AGREEMENT = 0.75
MIN_FREE_GB = 10
EXIT_FAILED, EXIT_RATE_LIMITED = 1, 2


class RateLimited(RuntimeError):
    pass


class Rejected(RuntimeError):
    pass


@dataclass
class Talk:
    id: str
    index: int
    seconds: int
    quoted: bool


def quoted_ids(root: Path) -> set[str]:
    return {m.group(1) for ledger in root.glob(LEDGERS) for m in ANCHOR.finditer(ledger.read_text("utf-8"))}


def list_talks(root: Path) -> list[Talk]:
    quoted = quoted_ids(root)
    talks = []
    for note in (root / "01_Videos").glob("*.md"):
        name = re.match(r"(\d+)-([A-Za-z0-9_-]{11})-", note.name)
        if not name:
            continue
        seconds = re.search(r"^duration_seconds: (\d+)", note.read_text("utf-8"), re.M)
        talks.append(Talk(name.group(2), int(name.group(1)), int(seconds.group(1)) if seconds else 0,
                          name.group(2) in quoted))
    return sorted(talks, key=lambda t: (not t.quoted, -t.index))


class Store:
    def __init__(self, transcripts: Path):
        self.raw = transcripts / "raw"
        self.dir = transcripts / "audio"
        self.parked_path = self.dir / "parked.json"

    def path(self, video_id: str) -> Path:
        return self.dir / f"{video_id}.vtt"

    def has(self, video_id: str) -> bool:
        return self.path(video_id).exists() or self.captions_came_from_this_model(video_id)

    def captions_came_from_this_model(self, video_id: str) -> bool:
        track = spoken_track(self.raw, video_id)
        if not track.exists():
            return False
        with track.open(encoding="utf-8", errors="ignore") as f:
            return ing.SPEECH_MODEL_MARK in f.read(400)

    def parked(self) -> dict[str, dict]:
        return json.loads(self.parked_path.read_text()) if self.parked_path.exists() else {}

    def _write(self, path: Path, text: str) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".partial")
        partial.write_text(text, encoding="utf-8")
        partial.replace(path)

    def save(self, video_id: str, vtt: str) -> None:
        self._write(self.path(video_id), vtt)
        parked = self.parked()
        if parked.pop(video_id, None):
            self._write(self.parked_path, json.dumps(parked, indent=1, sort_keys=True))

    def record_failure(self, video_id: str, why: str) -> int:
        parked = self.parked()
        attempts = parked.get(video_id, {}).get("attempts", 0) + 1
        parked[video_id] = {"attempts": attempts, "why": why}
        self._write(self.parked_path, json.dumps(parked, indent=1, sort_keys=True))
        return attempts


def waiting(talks: list[Talk], store: Store, everything: bool) -> list[Talk]:
    parked = store.parked()
    return [t for t in talks if (everything or t.quoted) and not store.has(t.id)
            and parked.get(t.id, {}).get("attempts", 0) < MAX_ATTEMPTS]


def download(video_id: str, folder: Path) -> Path:
    proc, audio = ing.download_audio(f"https://www.youtube.com/watch?v={video_id}", folder)
    if audio:
        return audio
    lines = (proc.stderr or "").strip().splitlines()
    why = lines[-1][:200] if lines else "no audio file"
    if re.search(r"HTTP Error 429|Too Many Requests|not a bot", proc.stderr or "", re.I):
        raise RateLimited(why)
    raise Rejected(f"download failed: {why}")


def agreement(heard: list[str], captions: list[str]) -> float:
    if not heard or not captions:
        return 0.0
    same = sum(b.size for b in difflib.SequenceMatcher(None, captions, heard, autojunk=False).get_matching_blocks())
    return 2 * same / (len(heard) + len(captions))


def check(segments: list[dict], vtt: str, talk: Talk, raw: Path) -> float | None:
    if not ing.looks_like_a_talk(segments):
        raise Rejected("transcript too short or looping")
    if talk.seconds and segments[-1]["end"] < MIN_COVERAGE * talk.seconds:
        raise Rejected(f"stops at {segments[-1]['end']:.0f}s of a {talk.seconds}s talk")
    captions = spoken_track(raw, talk.id)
    if not captions.exists():
        return None
    with tempfile.TemporaryDirectory() as tmp:
        candidate = Path(tmp) / "heard.vtt"
        candidate.write_text(vtt, encoding="utf-8")
        heard = [w.norm for w in load_word_stream(str(candidate))]
    score = agreement(heard, [w.norm for w in load_word_stream(str(captions))])
    if score < MIN_AGREEMENT:
        raise Rejected(f"only {score:.0%} of the words agree with the captions")
    return score


def process(talk: Talk, store: Store) -> float | None:
    with tempfile.TemporaryDirectory() as tmp:
        audio = download(talk.id, Path(tmp))
        try:
            segments = speech_to_text.transcribe(audio)
        except speech_to_text.SpeechModelError as exc:
            raise Rejected(f"transcription error: {exc}") from exc
    vtt = ing.speech_vtt(segments)
    score = check(segments, vtt, talk, store.raw)
    store.save(talk.id, vtt)
    return score


def problems(store: Store) -> list[str]:
    found = [f"{tool} is not installed" for tool in ("yt-dlp", "ffmpeg") if not shutil.which(tool)]
    if not speech_to_text.uv():
        found.append("uv is not installed")
    if not store.raw.is_dir():
        found.append(f"no transcripts at {store.raw}")
    elif shutil.disk_usage(store.raw).free < MIN_FREE_GB * 1e9:
        found.append(f"less than {MIN_FREE_GB} GB of disk is free")
    return found


def print_status(talks: list[Talk], store: Store) -> None:
    parked = store.parked()
    for name, group in (("quoted", [t for t in talks if t.quoted]), ("other", [t for t in talks if not t.quoted])):
        state = Counter("done" if store.has(t.id) else
                        "parked" if parked.get(t.id, {}).get("attempts", 0) >= MAX_ATTEMPTS else "waiting"
                        for t in group)
        hours = sum(t.seconds for t in group if not store.has(t.id)) / 3600
        print(f"[transcribe] {name}: {state['done']} done, {state['waiting']} waiting, "
              f"{state['parked']} parked, {hours:.0f}h of audio left")
    for video_id, entry in parked.items():
        print(f"[transcribe]   {video_id}: {entry['attempts']} failed attempt(s), {entry['why']}")


def run_queue(queue: list[Talk], store: Store, pause: float) -> int:
    failed = 0
    for position, talk in enumerate(queue):
        if position:
            time.sleep(pause)
        started = time.time()
        try:
            score = process(talk, store)
        except RateLimited as exc:
            print(f"[transcribe] {talk.id}: YouTube asks us to slow down, stopping ({exc})", flush=True)
            return EXIT_RATE_LIMITED
        except Rejected as exc:
            failed += 1
            attempts = store.record_failure(talk.id, str(exc))
            print(f"[transcribe] {talk.id}: REJECTED {attempts}/{MAX_ATTEMPTS}, {exc}", flush=True)
            continue
        matched = "no captions to compare" if score is None else f"{score:.0%} agrees with the captions"
        print(f"[transcribe] #{talk.index} {talk.id}: stored, {talk.seconds / 60:.0f} min of audio "
              f"in {time.time() - started:.0f}s, {matched}", flush=True)
    return EXIT_FAILED if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=8)
    ap.add_argument("--pause", type=float, default=30, help="seconds to wait between talks")
    ap.add_argument("--everything", action="store_true", help="also transcribe talks that no ledger quotes")
    ap.add_argument("--status", action="store_true", help="print the queue and stop")
    ap.add_argument("--only", nargs="+", metavar="VIDEO_ID", help="transcribe these talks, parked or not")
    ap.add_argument("--transcripts", type=Path, default=ing.TRANSCRIPT_DIR)
    args = ap.parse_args()

    store = Store(args.transcripts)
    talks = list_talks(ing.ROOT)
    if args.status:
        print_status(talks, store)
        return 0
    if found := problems(store):
        for problem in found:
            print(f"[transcribe] CANNOT START: {problem}")
        return EXIT_FAILED

    with LOCK.open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("[transcribe] another run is busy, nothing to do")
            return 0
        if args.only:
            queue = [t for t in talks if t.id in args.only and not store.has(t.id)]
        else:
            queue = waiting(talks, store, args.everything)[: args.limit]
        code = run_queue(queue, store, args.pause)
    print_status(talks, store)
    return code


if __name__ == "__main__":
    sys.exit(main())
