#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vtt import load_word_stream, normalize, spoken_track  # noqa: E402

REPO = Path(__file__).resolve().parents[3]

_ANCHOR = re.compile(
    r"\*\*Anchor:\*\*\s*`([A-Za-z0-9_-]{11})`\s*([0-9:.]+)\s*→\s*([0-9:.]+)")
_QUOTE = re.compile(r'\*\*Quote:\*\*\s*"(.+?)"\s*$')

NEGATIONS = {
    "no", "not", "never", "none", "nobody", "nothing", "neither", "nor",
    "without", "absence", "absent", "lack", "lacking", "fails", "fail",
    "cannot", "cant", "dont", "doesnt", "didnt", "isnt", "arent", "wasnt",
    "werent", "wont", "wouldnt", "shouldnt", "couldnt", "hasnt", "havent",
    "hadnt", "rarely", "hardly", "barely", "unless",
}
LOOKBACK = 6


def negations_in(tokens: list[str]) -> list[str]:
    return [t for t in tokens if t in NEGATIONS]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default="claims", help="ledger dir (claims | claims-2)")
    ap.add_argument("--transcripts", default=str(REPO / "99_Meta" / "transcripts" / "raw"))
    ap.add_argument("--lookback", type=int, default=LOOKBACK,
                    help=f"words before the quote to inspect (default {LOOKBACK})")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any quote is flagged")
    ap.add_argument("--count", action="store_true",
                    help="print COUNT=<n> as the last line, for the tiered gate runner")
    a = ap.parse_args()

    lines = (REPO / a.ledger / "Claims Ledger.md").read_text().split("\n")

    pairs: list[tuple[int, str, str, str]] = []
    pending: tuple[str, str] | None = None
    for i, ln in enumerate(lines):
        if m := _ANCHOR.search(ln):
            pending = (m.group(1), m.group(2))
            continue
        if pending and (m := _QUOTE.search(ln)):
            pairs.append((i + 1, pending[0], pending[1], m.group(1)))
            pending = None

    flagged: list[tuple] = []
    unreadable = 0
    for lineno, vid, start, quote in pairs:
        quote_norm = [n for n in (normalize(w) for w in quote.split()) if n]
        if negations_in(quote_norm):
            continue
        vtt = spoken_track(a.transcripts, vid)
        if not vtt.exists():
            unreadable += 1
            continue
        stream = load_word_stream(str(vtt))
        idx = next((k for k, w in enumerate(stream) if w.timestamp >= start), None)
        if idx is None:
            unreadable += 1
            continue
        before = [w.norm for w in stream[max(0, idx - a.lookback):idx]]
        if hits := negations_in(before):
            flagged.append((lineno, vid, start, quote, " ".join(
                w.word for w in stream[max(0, idx - a.lookback):idx]), hits))

    print(f"{a.ledger}: {len(pairs)} anchored quote(s) · {len(flagged)} with a negation in the "
          f"{a.lookback} words before them"
          + (f" · {unreadable} transcript(s) unreadable" if unreadable else ""))

    for lineno, vid, start, quote, before, hits in flagged:
        print(f"\n  L{lineno} {vid} {start}  (negation: {', '.join(sorted(set(hits)))})")
        print(f"    before: …{before}")
        print(f"    quote:  \"{quote[:96]}\"")

    if flagged:
        print("\nRead the tape for each. If the negation belongs to the quoted sentence, widen "
              "the anchor\nwith cli.py to the sentence boundary. If it belongs to the previous "
              "sentence, nothing is wrong.")
    if a.count:
        print(f"COUNT={len(flagged)}")
    return 1 if (a.strict and flagged) else 0


if __name__ == "__main__":
    sys.exit(main())
