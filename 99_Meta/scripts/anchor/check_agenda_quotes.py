#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

OPENER = re.compile(
    r"^\s*(i'?m going to|i am going to|i will|i'?d like to|i want to|today i|"
    r"let me (talk|show|walk)|we'?re going to talk|my talk|i'?m here to|"
    r"this talk is called|what i'?m going to)", re.I)

BOUND = re.compile(
    r"\b(talk|speak|share|show|present|discuss|argue|make the case|walk)\b"
    r"[^.]{0,34}\b(today|about how|to you|with you)\b", re.I)

ap = argparse.ArgumentParser()
ap.add_argument("--ledger", default="claims")
ap.add_argument("--strict", action="store_true", help="exit 1 if any hit")
ap.add_argument("--count", action="store_true",
                help="print COUNT=<n> as the last line, for the tiered gate runner")
a = ap.parse_args()

path = REPO / a.ledger / "Claims Ledger.md"
entry, hits = "?", []
for i, ln in enumerate(path.read_text().split("\n"), 1):
    m = re.match(r"^## (\d+)\)", ln)
    if m:
        entry = f"claims#{m.group(1)}"
        continue
    q = re.search(r'\*\*Quote:\*\* "(.*?)"', ln)
    if q and (OPENER.match(q.group(1)) or BOUND.search(q.group(1))):
        hits.append((entry, i, q.group(1)))

print(f"{a.ledger}: {len(hits)} quote(s) that announce rather than argue\n")
for e, ln, t in hits:
    print(f"  {e:<11} L{ln:<5} {t[:104]}")
if hits:
    print("\nCandidates, not verdicts: naming a source's thesis can be the honest\n"
          "choice. Read each against its claim before replacing it.")
if a.count:
    print(f"COUNT={len(hits)}")
sys.exit(1 if (a.strict and hits) else 0)
