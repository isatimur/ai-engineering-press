#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_ai_engineer_videos import load_existing_notes, NoteRecord  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
META_DIR = ROOT / "99_Meta"

MIN_CORE_TALKS = 6

CHAPTERS: dict[int, str] = {
    1: "The bottleneck moved",
    2: "Intent before specification",
    3: "What a specification is for",
    4: "Decomposition and the plan",
    5: "Execution under a spec",
    6: "The independence problem",
    7: "Gates that can actually fail",
    8: "Shipping, and the gap between merged and live",
    9: "Brownfield and spec rot",
    10: "The review wall",
    11: "The factory and its discontents",
    12: "How much process, and how far out of the loop",
}

SEED_FAMILIES: dict[str, str] = {
    "sdlc_pdlc": r"\b(SDLC|PDLC)\b",
    "software_factory": r"software[- ]factor(y|ies)|dark factory",
    "spec_driven": r"spec[- ]driven",
    "platform_engineering": r"platform engineering",
    "internal_developer_platform": r"internal developer platform|\bIDP\b",
    "agent_factory": r"agent factor(y|ies)",
    "assembly_line": r"assembly[- ]line",
    "openspec": r"\bopenspec\b",
    "spec_kit": r"spec[- ]?kit",
    "elephant_goldfish": r"goldfish|elephant[- ]goldfish",
}
SPEC_TRANSCRIPT_COUNTS: dict[str, int | None] = {
    "sdlc_pdlc": 62,
    "software_factory": 35,
    "spec_driven": 13,
    "platform_engineering": 9,
    "internal_developer_platform": 9,
    "agent_factory": 6,
    "assembly_line": 6,
    "openspec": 2,
    "spec_kit": 0,
    "elephant_goldfish": 0,
}

EXCLUDE_PLAYLIST_INDEXES: dict[int, str] = {
    673: "duplicate title of #743; summary mismatch",
    104: "false positive: inference platform, not a dev platform",
    521: "passing: AI platform team, not the lifecycle",
    627: "false positive: IDP means identity provider",
}

ASSIGN: dict[int, tuple[int, str]] = {
    831: (1, "core"), 1204: (1, "core"), 1216: (1, "core"), 62: (1, "core"),
    1222: (1, "core"), 1392: (1, "core"), 994: (1, "core"), 682: (1, "core"),
    60: (1, "core"), 872: (1, "core"),
    195: (1, "support"), 79: (1, "support"), 101: (1, "support"),
    36: (1, "support"), 5: (1, "support"), 424: (1, "support"),
    949: (1, "support"), 684: (1, "support"),
    1244: (2, "core"), 1245: (2, "core"), 162: (2, "core"), 160: (2, "core"),
    758: (2, "support"), 161: (2, "support"), 1042: (2, "support"),
    265: (3, "core"), 40: (3, "core"), 782: (3, "core"), 738: (3, "core"),
    106: (3, "core"), 729: (3, "support"),
    179: (4, "core"), 691: (4, "core"), 89: (4, "core"), 1044: (4, "core"),
    621: (4, "core"), 653: (4, "support"), 646: (4, "support"),
    438: (5, "core"), 633: (5, "core"), 182: (5, "core"), 42: (5, "core"),
    1330: (5, "core"), 996: (5, "core"),
    180: (5, "support"), 761: (5, "support"), 77: (5, "support"),
    1347: (6, "core"), 864: (6, "core"), 1250: (6, "core"), 995: (6, "core"),
    1091: (6, "core"), 210: (6, "core"), 1415: (6, "core"),
    1517: (6, "support"), 1433: (6, "support"), 305: (6, "support"),
    334: (7, "core"), 526: (7, "core"), 1310: (7, "core"), 1356: (7, "core"),
    837: (7, "core"), 731: (7, "core"), 687: (7, "core"),
    78: (7, "support"), 823: (7, "support"), 1098: (7, "support"),
    127: (7, "support"),
    1227: (8, "core"), 874: (8, "core"), 1224: (8, "core"), 993: (8, "core"),
    899: (8, "core"), 1514: (8, "core"), 1094: (8, "core"), 689: (8, "core"),
    168: (8, "support"), 178: (8, "support"), 266: (8, "support"),
    103: (8, "support"),
    292: (9, "core"), 991: (9, "core"), 1386: (9, "core"), 1237: (9, "core"),
    1276: (9, "core"), 57: (9, "core"),
    1445: (9, "support"), 1387: (9, "support"), 999: (9, "support"),
    1428: (10, "core"), 1432: (10, "core"), 1195: (10, "core"),
    1214: (10, "core"), 1280: (10, "core"), 1285: (10, "core"),
    1450: (10, "core"), 845: (10, "core"), 1021: (10, "core"),
    1041: (10, "core"),
    14: (10, "support"), 644: (10, "support"), 1074: (10, "support"),
    1256: (11, "core"), 1205: (11, "core"), 1206: (11, "core"),
    923: (11, "core"), 855: (11, "core"), 704: (11, "core"),
    629: (11, "core"), 743: (11, "core"), 1203: (11, "core"),
    1268: (11, "core"), 1210: (11, "core"), 1048: (11, "core"),
    924: (11, "core"),
    937: (11, "support"), 1361: (11, "support"), 785: (11, "support"),
    840: (11, "support"), 676: (11, "support"),
    1377: (12, "core"), 1306: (12, "core"), 1095: (12, "core"),
    357: (12, "core"), 35: (12, "core"), 711: (12, "core"),
    58: (12, "support"), 669: (12, "support"), 1235: (12, "support"),
    73: (12, "support"), 1: (12, "support"), 30: (12, "support"),
    1055: (12, "support"),
}


@dataclass
class ClassificationResult:
    seed_hits: dict[str, list[NoteRecord]] = field(default_factory=dict)
    seed_title_hits: dict[str, int] = field(default_factory=dict)
    chapters: dict[int, dict[str, list[NoteRecord]]] = field(default_factory=dict)
    excluded: list[tuple[NoteRecord, str]] = field(default_factory=list)
    seed_unassigned: dict[str, list[int]] = field(default_factory=dict)


def classify(records: list[NoteRecord]) -> ClassificationResult:
    by_index = {r.playlist_index: r for r in records}
    for idx in list(ASSIGN) + list(EXCLUDE_PLAYLIST_INDEXES):
        if idx not in by_index:
            raise SystemExit(f"curated playlist index #{idx} is not in the corpus")
    both = set(ASSIGN) & set(EXCLUDE_PLAYLIST_INDEXES)
    if both:
        raise SystemExit(f"indexes both assigned and excluded: {sorted(both)}")

    result = ClassificationResult()
    for family, pattern in SEED_FAMILIES.items():
        rx = re.compile(pattern, re.I)
        hits = [r for r in records if rx.search(f"{r.title} {r.summary}")]
        result.seed_hits[family] = hits
        result.seed_title_hits[family] = sum(1 for r in hits if rx.search(r.title))
        result.seed_unassigned[family] = sorted(
            r.playlist_index
            for r in hits
            if r.playlist_index not in ASSIGN
            and r.playlist_index not in EXCLUDE_PLAYLIST_INDEXES
        )

    for ch in CHAPTERS:
        result.chapters[ch] = {"core": [], "support": []}
    for idx, (ch, tier) in ASSIGN.items():
        result.chapters[ch][tier].append(by_index[idx])
    for idx, reason in EXCLUDE_PLAYLIST_INDEXES.items():
        result.excluded.append((by_index[idx], reason))
    for ch in result.chapters.values():
        for tier in ch:
            ch[tier].sort(key=lambda r: r.playlist_index)
    return result


def below_threshold(result: ClassificationResult) -> list[int]:
    return [
        ch for ch, tiers in result.chapters.items()
        if len(tiers["core"]) < MIN_CORE_TALKS
    ]


def shortlist_total(result: ClassificationResult) -> int:
    return sum(len(t["core"]) + len(t["support"]) for t in result.chapters.values())


def markdown_shortlist(result: ClassificationResult) -> str:
    lines: list[str] = []
    for ch, title in CHAPTERS.items():
        tiers = result.chapters[ch]
        lines += [
            f"### Ch {ch} - {title}",
            "",
            f"Core: {len(tiers['core'])}. Support: {len(tiers['support'])}.",
            "",
        ]
        for tier in ("core", "support"):
            for r in tiers[tier]:
                lines.append(f"- {tier}: #{r.playlist_index} {r.title}")
        lines.append("")
    return "\n".join(lines)


def build_report(records: list[NoteRecord], result: ClassificationResult) -> dict:
    return {
        "total_notes": len(records),
        "measured_on": "note title + summary (transcripts not tracked in git)",
        "seed_counts": {
            family: {
                "note_derived_title_or_summary": len(result.seed_hits[family]),
                "note_derived_title_only": result.seed_title_hits[family],
                "spec_transcript_full_text": SPEC_TRANSCRIPT_COUNTS[family],
                "unassigned_playlist_indexes": result.seed_unassigned[family],
            }
            for family in SEED_FAMILIES
        },
        "shortlisted_total": shortlist_total(result),
        "min_core_talks": MIN_CORE_TALKS,
        "chapters": {
            str(ch): {
                "title": CHAPTERS[ch],
                "core": len(t["core"]),
                "support": len(t["support"]),
            }
            for ch, t in result.chapters.items()
        },
        "chapters_below_threshold": below_threshold(result),
        "excluded": {
            f"#{r.playlist_index}": reason for r, reason in result.excluded
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--markdown", action="store_true",
                        help="print the per-chapter shortlist as Markdown and exit")
    args = parser.parse_args()

    records = load_existing_notes()
    result = classify(records)

    if args.markdown:
        print(markdown_shortlist(result))
        return

    print(json.dumps(build_report(records, result), indent=2))

    if args.dry_run:
        return

    (META_DIR / "third-book-classification.json").write_text(
        json.dumps(
            {
                "_generated_by": "99_Meta/scripts/classify_third_book.py",
                "_generated_at": datetime.now(timezone.utc)
                .replace(microsecond=0)
                .isoformat(),
                "_regenerate_after": "corpus-sync",
                "_measured_on": "note title + summary; transcripts not in git",
                "seed_counts": build_report(records, result)["seed_counts"],
                "chapters": {
                    str(ch): {
                        "title": CHAPTERS[ch],
                        "core": [r.note_name for r in t["core"]],
                        "support": [r.note_name for r in t["support"]],
                    }
                    for ch, t in result.chapters.items()
                },
                "chapters_below_threshold": below_threshold(result),
                "excluded": [
                    {"note_name": r.note_name, "reason": reason}
                    for r, reason in result.excluded
                ],
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
