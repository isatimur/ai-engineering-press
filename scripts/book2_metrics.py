#!/usr/bin/env python3
"""Turn Book 2 into numbers: sections, Claims, and the ratchet metrics.

One module, so the gate runner, the book loop's ratchet, and the status script
cannot disagree about what "anchored" or "meets D2" means. The rules are the
ones in docs/designs/book-loop.md (D1, D2, "Sections").

The ledger parse is deliberately NOT build_evidence.parse_ledger: that function
drops every Claim with no anchors and reads a missing Support level as
`moderate`. Both would let a chapter count as Finished against D1 rule 2. Only
the line-level regexes are shared, so an anchor counts here exactly when
evidence-2.json would publish it.

    python3 scripts/book2_metrics.py --report /tmp/prose.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_REPO / "99_Meta" / "scripts" / "anchor"))
from build_evidence import _ANCHOR, _QUOTE, _claim_blocks  # noqa: E402

LEDGER = "claims-2/Claims Ledger.md"
CHAPTER_GLOB = "public/drafting-2/*.md"
WORD_BAND = (1500, 4000)   # D1 rule 5; the one place the band lives

_HEADING = re.compile(r"^(#{2,3})\s+(.+?)\s*#*\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_SUPPORT = re.compile(r"\*\*Support level:\*\*\s*(\S+)")
_CANDIDATE_LINE = re.compile(r"\*\*Candidate chapters:\*\*(.*)")
_CHAPTER_NO = re.compile(r"Chapter\s+(\d+)")
_VERIFY_FAIL = re.compile(r"^\s+L(\d+)\s")


@dataclass
class Section:
    heading: str
    level: int
    start: int          # 1-based line of the heading
    end: int            # 1-based last line of the section
    body: str


@dataclass
class Claim:
    number: int
    text: str
    support_level: str | None
    candidates: set[int]
    anchors: list[tuple[str, str, int]] = field(default_factory=list)  # vid, quote, line


def split_sections(text: str) -> list[Section]:
    """H2 and H3 headings outside code fences each open a section that runs to
    the next H2 or H3. Text before the first heading belongs to no section. A
    section with an empty body is skipped."""
    lines = text.split("\n")
    heads: list[tuple[int, int, str]] = []   # index, level, heading
    in_fence = False
    for i, ln in enumerate(lines):
        if _FENCE.match(ln):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _HEADING.match(ln)
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))
    out: list[Section] = []
    for k, (i, level, heading) in enumerate(heads):
        end = heads[k + 1][0] - 1 if k + 1 < len(heads) else len(lines) - 1
        body = "\n".join(lines[i + 1:end + 1])
        if body.strip():
            out.append(Section(heading, level, i + 1, end + 1, body))
    return out


def _support(body: str) -> str | None:
    m = _SUPPORT.search(body)
    if not m:
        return None
    return m.group(1).lower().rstrip(".,;:!?*)") or None


def _candidates(body: str) -> set[int]:
    m = _CANDIDATE_LINE.search(body)
    if not m:
        return set()
    return {int(n) for n in re.findall(r"(?<!\d)(\d+)(?!\d)", m.group(1)) if 1 <= int(n) <= 8}


def parse_claims(ledger_path: str | Path) -> list[Claim]:
    """Every Claim block, with or without anchors."""
    text = Path(ledger_path).read_text(encoding="utf-8")
    # _claim_blocks yields bodies; recover each body's first line number.
    offsets = {m.group(1): text.count("\n", 0, m.end()) + 1
               for m in re.finditer(r"^##\s+(\d+)\)", text, re.MULTILINE)}
    claims: list[Claim] = []
    for number, claim_text, body in _claim_blocks(text):
        base = offsets.get(number, 0)
        anchors: list[tuple[str, str, int]] = []
        pending: tuple[str, int] | None = None
        for k, line in enumerate(body.split("\n")):
            a = _ANCHOR.search(line)
            if a:
                pending = (a.group(1), base + k)
                continue
            q = _QUOTE.search(line)
            if q and pending is not None:
                anchors.append((pending[0], q.group(1), pending[1]))
                pending = None
        claims.append(Claim(int(number), claim_text, _support(body), _candidates(body), anchors))
    return claims


def verify_failures(verify_output: str) -> set[int]:
    """Ledger line numbers of anchors that verify_ledger.py could not resolve."""
    return {int(m.group(1)) for ln in verify_output.splitlines()
            if (m := _VERIFY_FAIL.match(ln))}


def meets_d2(claim: Claim, failing_lines: set[int]) -> bool:
    return (claim.support_level in ("moderate", "strong")
            and bool(claim.anchors)
            and not any(line in failing_lines for _, _, line in claim.anchors))


def chapter_number(name: str) -> int | None:
    m = _CHAPTER_NO.search(name)
    return int(m.group(1)) if m else None


def load_exempt(baseline_path: str | Path) -> dict[str, list[str]]:
    """`exempt_sections` from a baseline file: {chapter file: [heading, …]}.

    Framing and synthesis sections argue from the chapter, not from a talk.
    Counting them as bare would push the loop to stuff a quote into each one.
    Only a human commit edits the list.
    """
    p = Path(baseline_path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8")).get("exempt_sections", {})


def measure(root: str | Path, prose_report: list[dict],
            failing_lines: set[int] | None = None,
            exempt: dict[str, list[str]] | None = None) -> dict:
    """The ratchet numbers and the per-section anchored flags for one tree.

    An exempt section is never bare. It still appears in `sections`, flagged.
    """
    root = Path(root)
    failing_lines = failing_lines or set()
    exempt = exempt or {}
    claims = parse_claims(root / LEDGER)
    by_chapter: dict[int, set[str]] = {}
    for c in claims:
        for ch in c.candidates:
            by_chapter.setdefault(ch, set()).update(v for v, _, _ in c.anchors)

    chapters: dict[str, dict] = {}
    for path in sorted(root.glob(CHAPTER_GLOB)):
        n = chapter_number(path.name)
        text = path.read_text(encoding="utf-8")
        spans = [r for r in prose_report if r["file"] == path.name]
        backing = by_chapter.get(n, set()) if n else set()
        skip = set(exempt.get(path.name, []))
        sections = []
        for s in split_sections(text):
            inside = [r for r in spans if s.start <= r["line"] <= s.end]
            anchored = any(r["matched"] and backing.intersection(r["video_ids"])
                           for r in inside)
            sections.append({"heading": s.heading, "start": s.start, "end": s.end,
                             "anchored": anchored, "exempt": s.heading in skip})
        chapters[path.name] = {
            "number": n,
            "words": len(text.split()),
            "quotes": len(spans),
            "unmatched": sum(1 for r in spans if not r["matched"]),
            "sections": sections,
            "bare": sum(1 for s in sections if not s["anchored"] and not s["exempt"]),
            # An exempt heading that matches no section is a typo or a renamed
            # heading; report it rather than silently exempting nothing.
            "unknown_exempt": sorted(skip - {s["heading"] for s in sections}),
        }

    return {
        "unmatched_quotes": sum(c["unmatched"] for c in chapters.values()),
        "d2_claims_in_use": sum(1 for c in claims if c.candidates and meets_d2(c, failing_lines)),
        "bare_sections": sum(c["bare"] for c in chapters.values()),
        "sections": sum(len(c["sections"]) for c in chapters.values()),
        "exempt_sections": sum(1 for c in chapters.values() for s in c["sections"] if s["exempt"]),
        "chapters": chapters,
    }


def compare(before: dict, after: dict) -> tuple[bool, list[str]]:
    """The ratchet: no number may move the wrong way. The deficit's own success
    condition is checked by the loop, not here."""
    reasons: list[str] = []
    for key in ("unmatched_quotes", "bare_sections"):
        if after[key] > before[key]:
            reasons.append(f"{key} rose {before[key]} -> {after[key]}")
    if after["d2_claims_in_use"] < before["d2_claims_in_use"]:
        reasons.append(f"d2_claims_in_use fell {before['d2_claims_in_use']} -> "
                       f"{after['d2_claims_in_use']}")
    for name, b in before["chapters"].items():
        a = after["chapters"].get(name)
        if a is None:
            reasons.append(f"{name} disappeared")
            continue
        for key in ("quotes", "words"):
            if a[key] < b[key] * 0.95:
                reasons.append(f"{name}: {key} fell more than 5% ({b[key]} -> {a[key]})")
    return not reasons, reasons


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", required=True,
                    help="verify_prose_quotes.py --report output for this tree")
    ap.add_argument("--root", default=str(_REPO))
    args = ap.parse_args()
    m = measure(args.root, json.loads(Path(args.report).read_text()),
                exempt=load_exempt(Path(args.root) / "scripts" / "book2_baseline.json"))
    for name, c in m["chapters"].items():
        print(f"  {name[:40]:42} words {c['words']:>5}  quotes {c['quotes']:>3}  "
              f"unmatched {c['unmatched']:>2}  bare {c['bare']}/{len(c['sections'])}")
    print(f"unmatched quotes {m['unmatched_quotes']} · bare sections "
          f"{m['bare_sections']}/{m['sections']} · D2 Claims in use {m['d2_claims_in_use']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
