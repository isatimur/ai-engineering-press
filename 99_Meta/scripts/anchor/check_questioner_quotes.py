#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PLAIN = REPO / "99_Meta" / "transcripts" / "plain"

ANCHOR = re.compile(r"\*\*Anchor:\*\*\s*`([A-Za-z0-9_-]{11})`")
QUOTE = re.compile(r'\*\*Quote:\*\*\s*"(.+?)"\s*$')

WINDOW = 300

NON_SPEECH = re.compile(r"^\s*\[[^\]]*\]\s*$")


def norm(text: str) -> str:
    t = text.replace("’", "'").replace("‘", "'")
    t = t.replace("“", '"').replace("”", '"').replace("—", "-")
    return re.sub(r"\s+", " ", t).lower()


def questioner_hit(flat: str, quote: str) -> tuple[str, str, str] | None:
    if ">>" not in flat:
        return None
    i = norm(flat).find(norm(quote))
    if i < 0:
        return None
    end = i + len(quote)
    tail = flat[end:end + WINDOW]
    boundary = tail.find(">>")
    if boundary < 0:
        return None
    gap = tail[:boundary]
    nxt = flat[end + boundary + 2:end + boundary + 160]
    if NON_SPEECH.match(nxt.split(">>")[0]):
        return None
    lead = flat[max(0, i - 200):i]
    if "?" not in gap and "?" not in lead[-120:]:
        return None
    return lead[-140:], gap, nxt


def pairs_from(ledger: Path) -> list[tuple[str, int, str, str]]:
    out: list[tuple[str, int, str, str]] = []
    entry, pending = "?", None
    for i, ln in enumerate(ledger.read_text().split("\n"), 1):
        m = re.match(r"^## (\d+)\)", ln)
        if m:
            entry = f"claims#{m.group(1)}"
            continue
        a = ANCHOR.search(ln)
        if a:
            pending = a.group(1)
            continue
        q = QUOTE.search(ln)
        if q and pending:
            out.append((entry, i, pending, q.group(1)))
            pending = None
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default="claims")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any hit")
    ap.add_argument("--count", action="store_true",
                    help="print COUNT=<n> as the last line, for the tiered gate runner")
    args = ap.parse_args()

    path = REPO / args.ledger
    if path.is_dir():
        path = path / "Claims Ledger.md"

    quotes = pairs_from(path)
    eligible = unlocated = no_markers = 0
    hits = []

    for entry, lineno, vid, quote in quotes:
        plain = PLAIN / f"{vid}.txt"
        if not plain.exists():
            continue
        flat = re.sub(r"\s+", " ", plain.read_text())
        if ">>" not in flat:
            no_markers += 1
            continue
        if norm(flat).find(norm(quote)) < 0:
            unlocated += 1
            continue
        eligible += 1

        found = questioner_hit(flat, quote)
        if found:
            hits.append((entry, lineno, vid, quote, *found))

    print(f"{args.ledger}: {len(hits)} quote(s) that look like the questioner "
          f"speaking, not the speaker\n")
    for entry, lineno, vid, quote, lead, gap, nxt in hits:
        print(f"  {entry} (L{lineno})  {vid}")
        print(f"    before: ...{lead}")
        print(f"    QUOTE:  {quote}")
        print(f"    after:  {gap}")
        print(f"    turn:   >> {nxt[:120]}\n")

    print(f"[coverage] {eligible} of {len(quotes)} quote(s) checked; "
          f"{no_markers} in transcripts with no '>>' turn markers, "
          f"{unlocated} not locatable in plain text.")
    if no_markers:
        print("[coverage] Unmarked transcripts cannot be checked at all. "
              "A clean run here does not mean the ledger has no misattributions.")
    if args.count:
        print(f"COUNT={len(hits)}")
    return 1 if (hits and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
