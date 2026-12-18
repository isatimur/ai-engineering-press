#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def entries(path: Path) -> list[tuple[int, str, int, int]]:
    parts = re.split(r"(?m)^## (\d+)\) ", path.read_text())[1:]
    out = []
    for i in range(0, len(parts), 2):
        num, body = int(parts[i]), parts[i + 1]
        m = re.search(r"\*\*Support level:\*\*\s*(\w+)", body)
        out.append((
            num,
            m.group(1) if m else "unset",
            len(re.findall(r"^  - \[\[", body, re.M)),
            len(re.findall(r"\*\*Anchor:\*\*", body)),
        ))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default="claims")
    ap.add_argument("--count", action="store_true",
                    help="print COUNT=<'strong' entries on fewer than 3 sources> "
                         "as the last line, for the tiered gate runner")
    args = ap.parse_args()

    path = REPO / args.ledger
    if path.is_dir():
        path = path / "Claims Ledger.md"

    rows = entries(path)
    print(f"{args.ledger}: {len(rows)} entries")
    print(f"  levels: {dict(Counter(lvl for _, lvl, _, _ in rows))}\n")

    for level in sorted({lvl for _, lvl, _, _ in rows}):
        group = [(n, s) for n, lvl, s, _ in rows if lvl == level]
        counts = [s for _, s in group]
        print(f"  {level}: {len(group)} entries, "
              f"median {statistics.median(counts):.0f} source(s), "
              f"range {min(counts)}-{max(counts)}")

    thin = sorted((n, s) for n, lvl, s, _ in rows if lvl == "strong" and s < 3)
    if thin:
        print(f"\n  'strong' on fewer than 3 sources ({len(thin)}):")
        print("    " + ", ".join(f"claims#{n} ({s})" for n, s in thin))

    single = sorted((n, lvl) for n, lvl, s, _ in rows if s == 1)
    if single:
        print(f"\n  single-source entries ({len(single)}):")
        print("    " + ", ".join(f"claims#{n} [{lvl}]" for n, lvl in single))

    print("\nA count is not a rubric. Read the entry before re-rating it — one "
          "on-point\nsource can outweigh three adjacent ones.")
    if args.count:
        print(f"COUNT={len(thin)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
