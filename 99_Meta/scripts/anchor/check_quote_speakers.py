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

LEAD = re.compile(
    r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z'’]+){0,2})(?:'s|’s)?\s+"
    r"(?:says?|said|puts?|put|insists?|argues?|notes?|noted|calls?|describes?|"
    r"reports?|observes?|warns?|frames?|adds?|tells?|explains?|states?)\b"
)
TRAILING = re.compile(r"\bsays\s+([A-Z][a-z]+(?:\s+[A-Z][a-z'’]+){0,2})")
POSSESSIVE = re.compile(
    r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z'’]+){0,2})(?:'s|’s)\s+"
    r"(?:\w+\s+){1,2}"
    r"(?:says?|said|puts?|put|insists?|argues?|notes?|noted|calls?|describes?|"
    r"reports?|observes?|warns?|frames?|adds?|tells?|explains?|states?|lands?)\b"
)

PAREN = re.compile(r"\(([A-Z][a-z]+(?:\s+[A-Z][a-z'’]+){0,2})\s*(?:,|\))")

RELAYED_BY = re.compile(r"\([A-Z][^(),]*,\s*(?:quoted|cited)\s+by\s+([A-Z][^(),]*[^(),\s])")

ALL_NAMES = re.compile(r"\b([A-Z][a-z]+\s+[A-Z][a-z'\u2019]+)\b")

IGNORE = {"The", "This", "That", "And", "But", "For", "One", "His", "Her", "Their",
          "Every", "Most", "Both", "When", "While", "What", "How", "Why", "Here"}

def credited_names(lead: str, tail: str) -> list[str]:
    names = (LEAD.findall(lead) + POSSESSIVE.findall(lead)
             + TRAILING.findall(tail) + PAREN.findall(tail))
    return [n for n in names if n.split()[0] not in IGNORE]


def attribution_holds(lead: str, tail: str, matched_slugs: list[str]) -> bool:
    window = credited_names(lead, tail) + RELAYED_BY.findall(tail) + [
        n for n in ALL_NAMES.findall(lead) if n.split()[0] not in IGNORE
    ]
    return any(n.split()[-1].lower() in sl for n in window for sl in matched_slugs)


_SUMMARY_OPEN = re.compile(r"^## Summary\s*\n+(.{0,160})", re.MULTILINE)


def presenter_text(note: str) -> str:
    m = _SUMMARY_OPEN.search(note)
    return m.group(1) if m else ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", default="public/drafting/Chapter *.md")
    ap.add_argument("--min-words", type=int, default=4)
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 if any misattribution candidate is found (for CI)")
    a = ap.parse_args()

    slug = {}
    for p in VIDEOS.glob("*.md"):
        m = re.match(r"^\d+-([A-Za-z0-9_-]{11})-(.+)$", p.stem)
        if m:
            slug[m.group(1)] = (m.group(2).replace("-", " ") + " "
                                + presenter_text(p.read_text(errors="ignore"))).lower()

    corpus = {p.stem: norm(p.read_text(errors="ignore")).split()
              for p in PLAIN.iterdir() if p.is_file()}
    print(f"{len(corpus)} transcripts · {len(slug)} video slugs\n")

    checked = flagged = 0
    for f in sorted(REPO.glob(a.glob)):
        text = f.read_text()
        for m in re.finditer(r'[“"]([^”"\n]{20,300})[”"]', text):
            q = m.group(1)
            frags = [norm(x).split() for x in re.split(r"\s*(?:\.\.\.|…)\s*", q)]
            frags = [t for t in frags if len(t) >= a.min_words]
            if not frags:
                continue
            where = [vid for vid, body in corpus.items()
                     if all(subseq_match(t, body) for t in frags)]
            if not where:
                continue
            checked += 1

            lead = text[max(0, m.start() - 260):m.start()]
            tail = text[m.end():m.end() + 90]
            names = credited_names(lead, tail)
            if not names:
                continue
            if attribution_holds(lead, tail, [slug.get(v, "") for v in where]):
                continue
            credited = names[-1]
            surname = credited.split()[-1].lower()
            flagged += 1
            print(f"  {f.name}\n    credited to : {credited!r} (surname {surname!r})")
            print(f"    words found in: {[slug.get(v, v)[:64] for v in where[:2]]}")
            print(f"    quote: {q[:110]!r}\n")

    print(f"{checked} attributed+matched span(s) checked · {flagged} misattribution candidate(s)")
    return 1 if (flagged and a.strict) else 0


if __name__ == "__main__":
    raise SystemExit(main())
