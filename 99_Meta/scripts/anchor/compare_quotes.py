#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_evidence import to_seconds  # noqa: E402
from verify_ledger import read_pairs  # noqa: E402
from vtt import load_word_stream, normalize  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
MARGIN_SECONDS = 15
SLOWEST_WORDS_PER_SECOND = 1.2
MAX_EDIT_SHARE = 0.5
SWAP_COST, GAP_COST = 10, 11
FILLERS = {"um", "uh", "erm", "percent"}
NUMBER_WORDS = {word: str(n) for n, word in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}
NEGATIONS = {"no", "not", "never", "none", "nothing", "without", "cannot"}


@dataclass
class Difference:
    book: str
    heard: str

    @property
    def changes_meaning(self) -> bool:
        def signals(text: str) -> list[str]:
            return [w for w in text.split() if any(c.isdigit() for c in w) or w in NEGATIONS or w.endswith("nt")]
        return signals(self.book) != signals(self.heard)


@dataclass
class Verdict:
    ledger: str
    line: int
    video_id: str
    start: str
    quote: str
    found: bool
    differences: list[Difference]


def plain_words(tokens: list[str]) -> list[str]:
    out: list[str] = []
    for token in tokens:
        for part in re.split(r"[-–—/]", token):
            word = normalize(part)
            word = NUMBER_WORDS.get(word, word)
            if word and word not in FILLERS and (not out or out[-1] != word):
                out.append(word)
    return out


def join_split_words(words: list[str], vocabulary: set[str]) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(words):
        pair = "".join(words[i:i + 2])
        joined = i + 1 < len(words) and pair in vocabulary
        out.append(pair if joined else words[i])
        i += 2 if joined else 1
    return out


def align(quote: list[str], heard: list[str]) -> list[tuple[str, str]]:
    rows, cols = len(quote) + 1, len(heard) + 1
    cost = [[0] * cols for _ in range(rows)]
    for i in range(1, rows):
        cost[i][0] = i * GAP_COST
        for j in range(1, cols):
            cost[i][j] = min(cost[i - 1][j - 1] + SWAP_COST * (quote[i - 1] != heard[j - 1]),
                             cost[i - 1][j] + GAP_COST, cost[i][j - 1] + GAP_COST)
    i, j = rows - 1, min(range(cols), key=lambda c: cost[-1][c])
    steps = []
    while i:
        if j and cost[i][j] == cost[i - 1][j - 1] + SWAP_COST * (quote[i - 1] != heard[j - 1]):
            steps.append((quote[i - 1], heard[j - 1]))
            i, j = i - 1, j - 1
        elif cost[i][j] == cost[i - 1][j] + GAP_COST:
            steps.append((quote[i - 1], ""))
            i -= 1
        else:
            steps.append(("", heard[j - 1]))
            j -= 1
    return steps[::-1]


def differences(steps: list[tuple[str, str]]) -> list[Difference]:
    found: list[Difference] = []
    group: list[tuple[str, str]] = []
    for step in [*steps, ("", "")]:
        if step[0] != step[1]:
            group.append(step)
            continue
        if group:
            book, heard = ([w for w in side if w] for side in zip(*group))
            if "".join(book) != "".join(heard):
                found.append(Difference(" ".join(book), " ".join(heard)))
        group = []
    return found


def compare(quote: str, start: str, stream: list) -> tuple[bool, list[Difference]]:
    wanted = plain_words(quote.split())
    begin = to_seconds(start) - MARGIN_SECONDS
    end = to_seconds(start) + len(wanted) / SLOWEST_WORDS_PER_SECOND + MARGIN_SECONDS
    heard = plain_words([w.word for w in stream if begin <= to_seconds(w.timestamp) <= end])
    heard = join_split_words(heard, set(wanted))
    wanted = join_split_words(wanted, set(heard))
    steps = align(wanted, heard)
    edits = sum(book != spoken for book, spoken in steps)
    return edits <= MAX_EDIT_SHARE * len(wanted), differences(steps)


def compare_ledgers(ledgers: list[Path], heard_dir: Path) -> tuple[list[Verdict], int]:
    verdicts, unheard, streams = [], 0, {}
    for ledger in ledgers:
        for pair in read_pairs(ledger.read_text(encoding="utf-8").splitlines())[0]:
            track = heard_dir / f"{pair.video_id}.vtt"
            if not track.exists():
                unheard += 1
                continue
            if pair.video_id not in streams:
                streams[pair.video_id] = load_word_stream(str(track))
            found, differs = compare(pair.quote, pair.start, streams[pair.video_id])
            verdicts.append(Verdict(ledger.parent.name, pair.line, pair.video_id, pair.start,
                                    pair.quote, found, differs))
    return verdicts, unheard


def describe(v: Verdict) -> str:
    link = f"https://youtu.be/{v.video_id}?t={max(to_seconds(v.start) - 3, 0)}"
    lines = [f"- `{v.ledger}` line {v.line}, {link}", f"  - book: \"{v.quote}\""]
    if not v.found:
        return "\n".join([*lines, "  - the audio transcript does not have this quote here"])
    return "\n".join(lines + [f"  - book has **{d.book or '(nothing)'}**, the audio has **{d.heard or '(nothing)'}**"
                              for d in v.differences])


def report(verdicts: list[Verdict], unheard: int) -> str:
    missing = [v for v in verdicts if not v.found]
    differing = [v for v in verdicts if v.found and v.differences]
    serious = [v for v in differing if any(d.changes_meaning for d in v.differences)]
    minor = [v for v in differing if v not in serious]
    out = ["# Quotes compared with a local transcript", "",
           f"{len(verdicts)} quotes compared, {len(verdicts) - len(missing) - len(differing)} identical, "
           f"{len(differing)} differ, {len(missing)} not heard, {unheard} have no local transcript yet."]
    if missing or differing:
        out += ["", "Two transcripts disagree on the quotes below. Listen before you change a book."]
    for title, group in (("Not heard at the anchor", missing), ("A number or a negation differs", serious),
                         ("Other wording differs", minor)):
        if group:
            out += ["", f"## {title} ({len(group)})", "", *map(describe, group)]
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcripts", type=Path, default=REPO / "99_Meta" / "transcripts")
    ap.add_argument("--out", type=Path, help="write the report to this file")
    args = ap.parse_args()
    verdicts, unheard = compare_ledgers(sorted(REPO.glob("claims*/Claims Ledger.md")), args.transcripts / "audio")
    text = report(verdicts, unheard)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(text.splitlines()[2])
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
