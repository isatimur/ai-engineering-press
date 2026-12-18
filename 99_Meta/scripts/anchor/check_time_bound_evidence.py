#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

_MARKERS = ("**Superseded", "**Newer edition",
            "**Prescription superseded", "**Currency checked")

PATTERNS = {
    "novelty": (
        r"\b(no one|nobody)\b[^.]{0,40}\b(is |are |has |have )?(doing|does|done|built|building)\b"
        r"|\bnot yet\b|\bnobody'?s (doing|building|built|done|shipped)\b"
        r"|\bdoesn't exist\b|\bdon't exist\b"
        r"|\breally new\b|\bbrand new\b|\bfirst time (anyone|someone)\b|\bno one has\b"
    ),
    "currency": r"\btoday\b|\bright now\b|\bcurrently\b|\bat the moment\b|\bthese days\b|\bas of now\b",
    "trend": r"\bbecoming more\b|\bmore and more\b|\bincreasingly\b|\bstarting to\b|\bbeginning to\b",
    "version": r"\bGPT-?\d|\bo[134]\b|\bClaude \d|\bGemini \d|\bLlama ?\d|\bdavinci\b|\bv\d+\b",
    "numeric": r"\$\s?\d|\b\d{1,3}%|\b\d+x\b|\bper (million|token|thousand)\b",
}

SEVERITY = ["novelty", "version", "trend", "currency", "numeric"]

_SPEECH_ACT = (r"\b(talk|speak|tell|show|present|discuss|declar\w+|share|walk)\b[^.]{0,40}\btoday\b"
               r"|\btoday\b[^.]{0,20}\b(I'?m|we'?re|I will|we will)\b")

ap = argparse.ArgumentParser()
ap.add_argument("--ledger", default="claims", help="ledger dir (claims | claims-2)")
ap.add_argument("--count", action="store_true",
                help="print COUNT=<n> as the last line, for the tiered gate runner")
ap.add_argument("--strict", action="store_true",
                help="exit 1 if unmarked time-bound evidence exists")
ap.add_argument("--max-age-days", type=int, default=None, metavar="N",
                help="treat a 'still current' verdict older than N days as due "
                     "for re-review. A verdict that the corpus has NOT overtaken "
                     "a quote is only true on the day it was made: the corpus "
                     "grows every day, so 'checked, still current' has a shelf "
                     "life of its own. Terminal verdicts (**Superseded**, "
                     "**Prescription superseded**) never expire — the fact is "
                     "already recorded as dead and no amount of new corpus "
                     "revives it. With --strict, an expired verdict exits 1.")
a = ap.parse_args()

path = REPO / a.ledger / "Claims Ledger.md"
lines = path.read_text().split("\n")

entry = "?"
findings: list[tuple[str, str, str, bool]] = []
for i, ln in enumerate(lines):
    m = re.match(r"^## (\d+)\)", ln)
    if m:
        entry = f"claims#{m.group(1)}"
        continue
    q = re.search(r'\*\*Quote:\*\* "(.*?)"', ln)
    if not q:
        continue
    text = q.group(1)
    kinds = [k for k in SEVERITY if re.search(PATTERNS[k], text, re.I)]
    if kinds == ["currency"] and re.search(_SPEECH_ACT, text, re.I):
        continue
    if not kinds:
        continue
    marked = False
    verdict_lines: list[str] = []
    for nxt in lines[i + 1:i + 7]:
        if any(m in nxt for m in _MARKERS):
            marked = True
            verdict_lines.append(nxt)
            continue
        if "**Quote:**" in nxt or nxt.startswith("  - [["):
            break
    findings.append((entry, kinds[0], text, marked, verdict_lines))

unmarked = [f for f in findings if not f[3]]
marked = [f for f in findings if f[3]]

_TERMINAL = ("**Superseded", "**Prescription superseded")
_DATE = re.compile(r"\((\d{4}-\d{2}-\d{2})\)")
expired: list[tuple] = []
undated: list[tuple] = []
if a.max_age_days is not None:
    today = date.today()
    for f in marked:
        verdicts = f[4]
        if any(t in v for v in verdicts for t in _TERMINAL):
            continue
        dates = [m.group(1) for v in verdicts if (m := _DATE.search(v))]
        if not dates:
            undated.append(f)
            continue
        newest = max(dates)
        age = (today - date.fromisoformat(newest)).days
        if age > a.max_age_days:
            expired.append((f, age, newest))

print(f"{a.ledger}: {len(findings)} time-bound quote(s) — "
      f"{len(marked)} marked (reviewed), "
      f"{len(unmarked)} unmarked"
      + (f", {len(expired)} verdict(s) past {a.max_age_days}d"
         + (f", {len(undated)} undated" if undated else "")
         if a.max_age_days is not None else "")
      + "\n")

if expired:
    print(f"--- 'still current' verdicts older than {a.max_age_days} days "
          f"(re-check against the newer corpus)")
    for f, age, when in sorted(expired, key=lambda x: -x[1]):
        print(f"  {f[0]:<12} [{f[1]}] checked {when} ({age}d ago): {f[2][:76]}")
    print()
if undated:
    print("--- verdicts with no (YYYY-MM-DD) date, so their age is unknowable")
    for f in undated:
        print(f"  {f[0]:<12} [{f[1]}]: {f[2][:76]}")
    print()

for kind in SEVERITY:
    group = [f for f in unmarked if f[1] == kind]
    if not group:
        continue
    print(f"--- {kind} ({len(group)})")
    for e, _, t, *_ in group:
        print(f"  {e:<11} {t[:112]}")
    print()

if marked:
    print("--- already reviewed (Superseded, Newer edition, Prescription superseded or Currency checked)")
    for e, k, t, *_ in marked:
        print(f"  {e:<11} [{k}] {t[:96]}")

print("\nA flag is evidence with a shelf life, not a defect. Check whether the "
      "newer corpus\nhas overtaken it; if so mark it in place, never by deleting.")
if a.count:
    print(f"COUNT={len(unmarked) + len(expired) + len(undated)}")
sys.exit(1 if (a.strict and (unmarked or expired or undated)) else 0)
