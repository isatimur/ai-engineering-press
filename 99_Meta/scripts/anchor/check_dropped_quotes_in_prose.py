#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

BOOKS = {
    "1": ("claims/Claims Ledger.md", ["website/src/content/chapter-*.md"]),
    "2": ("claims-2/Claims Ledger.md", ["website/src/content-2/chapter-*.md"]),
}
QUOTE_LINE = re.compile(r'\*\*Quote:\*\*\s*"(.+?)"\s*$', re.M)
PROSE_SPAN = re.compile(r'[“"]([^”"]{20,300})[”"]')
MIN_PROBE_WORDS = 6


def norm(text: str) -> str:
    t = text.replace("’", "'").replace("‘", "'")
    t = t.replace("“", '"').replace("”", '"').replace("—", "-")
    return re.sub(r"\s+", " ", t).strip().lower()


def ledger_at(rev: str, path: str) -> set[str] | None:
    try:
        text = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=REPO,
                              capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        return None
    return set(QUOTE_LINE.findall(text))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", required=True,
                    help="revision to compare against (the state before the audit)")
    ap.add_argument("--book", choices=sorted(BOOKS), help="default: both")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any hit")
    ap.add_argument("--count", action="store_true",
                    help="print COUNT=<n> as the last line. A skipped book prints "
                         "no COUNT, so the gate runner fails it.")
    args = ap.parse_args()

    total = 0
    skipped_any = False
    for book in ([args.book] if args.book else sorted(BOOKS)):
        ledger, globs = BOOKS[book]
        before = ledger_at(args.since, ledger)
        if before is None:
            print(f"book {book}: no ledger at {args.since} — skipped\n")
            skipped_any = True
            continue
        now = ledger_at("HEAD", ledger) or set()
        dropped = sorted(before - now)

        chapters = [p for g in globs for p in sorted(REPO.glob(g))]
        bodies = {p: norm(p.read_text()) for p in chapters}

        hits = []
        for quote in dropped:
            words = norm(quote).split()
            if len(words) < MIN_PROBE_WORDS:
                continue
            probe = " ".join(words[:9])
            for path, body in bodies.items():
                if probe in body:
                    hits.append((path.name, quote))
                    break

        print(f"book {book}: {len(dropped)} quote(s) removed from the ledger since "
              f"{args.since}; {len(hits)} still in prose")
        for name, quote in hits:
            print(f"  {name}\n    {quote[:150]}")
        print()
        total += len(hits)

    if total:
        print("Read the prose around each. The quote is probably still verbatim — the\n"
              "question is whether the passage still leans on it for the thing the audit\n"
              "removed it for.")
    if args.count and not skipped_any:
        print(f"COUNT={total}")
    return 1 if (total and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
