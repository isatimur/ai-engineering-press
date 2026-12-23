#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_evidence import ANCHOR, QUOTE, to_seconds  # noqa: E402
from vtt import TimedWord, load_word_stream, normalize  # noqa: E402

_REPO = Path(__file__).resolve().parents[3]
_ANCHOR_LABEL = "**Anchor:**"
_CAPTION_SUFFIXES = (".en.vtt", ".en-orig.vtt")
MAX_DRIFT_SECONDS = 10


@dataclass
class Pair:
    line: int
    video_id: str
    start: str
    quote: str


def read_pairs(lines: list[str]) -> tuple[list[Pair], list[str]]:
    pairs: list[Pair] = []
    problems: list[str] = []
    pending: tuple[int, str, str] | None = None

    def report_missing_quote() -> None:
        if pending:
            problems.append(f"  L{pending[0]} {pending[1]}: anchor has no readable quote")

    for number, line in enumerate(lines, 1):
        anchor = ANCHOR.search(line)
        if anchor or _ANCHOR_LABEL in line or line.startswith("## "):
            report_missing_quote()
            pending = (number, anchor.group(1), anchor.group(2)) if anchor else None
            if _ANCHOR_LABEL in line and not anchor:
                problems.append(f"  L{number}: anchor line does not parse: {line.strip()[:80]}")
            continue
        quote = QUOTE.search(line)
        if quote and pending:
            pairs.append(Pair(*pending, quote.group(1)))
            pending = None
    report_missing_quote()
    return pairs, problems


def words_of(text: str) -> list[str]:
    return [n for n in map(normalize, text.split()) if n]


def exact_positions(body: list[str], wanted: list[str]) -> list[int]:
    if not wanted:
        return []
    size = len(wanted)
    return [i for i in range(len(body) - size + 1)
            if body[i] == wanted[0] and body[i:i + size] == wanted]


def exact_times(streams: list[list[TimedWord]], quote: str) -> list[str]:
    wanted = words_of(quote)
    return [stream[i].timestamp for stream in streams
            for i in exact_positions([w.norm for w in stream], wanted)]


def problem_with(pair: Pair, raw_dir: Path) -> str | None:
    tracks = [raw_dir / f"{pair.video_id}{suffix}" for suffix in _CAPTION_SUFFIXES]
    streams = [load_word_stream(str(t)) for t in tracks if t.exists()]
    if not streams:
        return "no transcript on disk"
    times = exact_times(streams, pair.quote)
    if not times:
        return f"quote NOT FOUND word for word\n        quote: {pair.quote[:80]}"
    anchored = to_seconds(pair.start)
    nearest = min(times, key=lambda t: abs(to_seconds(t) - anchored))
    if abs(to_seconds(nearest) - anchored) > MAX_DRIFT_SECONDS:
        return f"quote is spoken at {nearest}, but the anchor says {pair.start}"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default="claims/Claims Ledger.md")
    ap.add_argument("--transcripts", default=str(_REPO / "99_Meta" / "transcripts" / "raw"))
    ap.add_argument("--quiet", action="store_true", help="only print failures and the summary")
    args = ap.parse_args()

    ledger = _REPO / args.ledger
    if ledger.is_dir():
        ledger = ledger / "Claims Ledger.md"
    pairs, failures = read_pairs(ledger.read_text(encoding="utf-8").splitlines())
    print(f"[verify] {ledger.name}: {len(pairs)} anchor/quote pairs")

    resolved = 0
    for pair in pairs:
        problem = problem_with(pair, Path(args.transcripts))
        if problem:
            failures.append(f"  L{pair.line} {pair.video_id}: {problem}")
            continue
        resolved += 1
        if not args.quiet:
            print(f"  L{pair.line} {pair.video_id}: OK")

    print(f"[verify] resolved {resolved}/{len(pairs)}")
    if not pairs:
        failures.append("  the ledger has no anchor/quote pair, so nothing was checked")
    if failures:
        print(f"\nFAILURES ({len(failures)}):")
        print("\n".join(failures))
        return 1
    print("PASS — every anchor resolves to its quote.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
