#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ANCHOR = re.compile(r"\*\*Anchor:\*\* `([A-Za-z0-9_-]{11})` ([0-9:.]+)")
QUOTE = re.compile(r'\*\*Quote:\*\*\s*"(.+?)"\s*$')


def seconds(stamp: str) -> float:
    h, m, s = stamp.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default="claims")
    ap.add_argument("--cutoff", type=float, default=90.0,
                    help="seconds; anchors before this are listed (default 90)")
    args = ap.parse_args()

    path = REPO / args.ledger
    if path.is_dir():
        path = path / "Claims Ledger.md"

    rows, entry, pending = [], "?", None
    for i, ln in enumerate(path.read_text().split("\n"), 1):
        h = re.match(r"^## (\d+)\)", ln)
        if h:
            entry = f"claims#{h.group(1)}"
            continue
        a = ANCHOR.search(ln)
        if a:
            pending = (entry, i, a.group(1), seconds(a.group(2)))
            continue
        q = QUOTE.search(ln)
        if q and pending:
            rows.append((*pending, q.group(1)))
            pending = None

    early = sorted((r for r in rows if r[3] < args.cutoff), key=lambda r: r[3])
    pct = 100 * len(early) / len(rows) if rows else 0
    print(f"{args.ledger}: {len(early)} of {len(rows)} anchors ({pct:.0f}%) "
          f"land in the first {args.cutoff:.0f}s\n")
    for ent, lineno, vid, t, quote in early:
        print(f"  {t:6.1f}s  {ent:<11} L{lineno:<5} {vid}")
        print(f"          {quote[:104]}")

    print("\nRead these first. An early anchor is a place to look, not a verdict — "
          "speakers do\nsometimes state their thesis in the opening minute and mean it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
