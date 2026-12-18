#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_prose_quotes import norm, subseq_match  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
PLAIN = REPO / "99_Meta" / "transcripts" / "plain"
VIDEOS = REPO / "01_Videos"

ap = argparse.ArgumentParser()
ap.add_argument("--glob", default="public/drafting/Chapter *.md")
ap.add_argument("--min-words", type=int, default=3)
ap.add_argument("--strict", action="store_true",
                help="exit 1 if any title-as-speech span is found (for CI)")
a = ap.parse_args()

titles: dict[str, str] = {}
for p in VIDEOS.glob("*.md"):
    m = re.match(r"^\d+-([A-Za-z0-9_-]{11})-(.+)$", p.stem)
    if m:
        titles[m.group(2).replace("-", " ")] = m.group(1)
print(f"{len(titles)} talk titles · ", end="", flush=True)

corpus = {p.stem: norm(p.read_text(errors="ignore")).split()
          for p in PLAIN.iterdir() if p.is_file()}
print(f"{len(corpus)} transcripts\n")

findings = 0
for f in sorted(REPO.glob(a.glob)):
    text = f.read_text()
    for q in re.findall(r'[“"]([^”"\n]{8,200})[”"]', text):
        toks = norm(q).split()
        if len(toks) < a.min_words:
            continue
        hit = next((vid for t, vid in titles.items()
                    if subseq_match(toks, norm(t).split(), max_gap=2)), None)
        if not hit:
            continue
        if any(subseq_match(toks, body) for body in corpus.values()):
            continue
        lead = text[max(0, text.find(q) - 90):text.find(q)].lower()
        if re.search(r"\btitles?\b|\bsubtitle\b|\btitled\b", lead):
            continue
        findings += 1
        print(f"  {f.name}\n    quoted: {q!r}\n    matches title of {hit}, "
              f"and is in NO transcript\n")

print(f"{findings} quoted span(s) that are talk titles nobody said on stage")
sys.exit(1 if (findings and a.strict) else 0)
