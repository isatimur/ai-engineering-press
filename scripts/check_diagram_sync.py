#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SECTIONS = ("overview", "openers", "concepts", "inline", "maps", "dividers")


def manifest_path() -> Path:
    return REPO / "website" / "src" / "data" / "diagram-manifest.json"

def source_dir(section: str) -> Path:
    return REPO / "diagrams" if section in ("overview", "openers") else REPO / "diagrams" / section


def last_commit(path: Path) -> str | None:
    rel = path.relative_to(REPO)
    out = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", str(rel)],
        cwd=REPO, capture_output=True, text=True,
    )
    value = out.stdout.strip()
    return value or None


def committed_after(later: str, earlier: str) -> bool:
    if later == earlier:
        return False
    out = subprocess.run(
        ["git", "merge-base", "--is-ancestor", earlier, later],
        cwd=REPO, capture_output=True, text=True,
    )
    return out.returncode == 0


def is_dirty(path: Path) -> bool:
    rel = path.relative_to(REPO)
    out = subprocess.run(
        ["git", "status", "--porcelain", "--", str(rel)],
        cwd=REPO, capture_output=True, text=True,
    )
    return bool(out.stdout.strip())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entries() -> list[tuple[str, str, str]]:
    data = json.loads(manifest_path().read_text())
    missing_sections = [s for s in SECTIONS if s not in data]
    if missing_sections:
        raise SystemExit(f"manifest is missing section(s): {missing_sections}")
    return [(s, e["sourceFile"], e["src"]) for s in SECTIONS for e in data[s]]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true", help="print only problems")
    ap.add_argument("--repo", type=Path, default=None,
                    help="check a different tree (the tests build fixtures)")
    args = ap.parse_args()

    if args.repo:
        global REPO
        REPO = args.repo.resolve()

    missing_source: list[str] = []
    missing_png: list[str] = []
    stale: list[str] = []
    missing_web: list[str] = []
    web_differs: list[str] = []
    unknown_history: list[str] = []
    checked = 0

    for section, source_file, web_src in entries():
        src = source_dir(section) / source_file
        png = src.with_suffix(".png")
        web = REPO / "website" / "public" / web_src.lstrip("/")

        if not src.exists():
            missing_source.append(str(src.relative_to(REPO)))
            continue
        if not png.exists():
            missing_png.append(str(png.relative_to(REPO)))
            continue
        checked += 1

        src_c, png_c = last_commit(src), last_commit(png)
        if is_dirty(png):
            pass
        elif src_c is None or png_c is None:
            unknown_history.append(str(src.relative_to(REPO)))
        elif committed_after(src_c, png_c):
            stale.append(str(src.relative_to(REPO)))

        if not web.exists():
            missing_web.append(str(web.relative_to(REPO)))
        elif sha256(png) != sha256(web):
            web_differs.append(str(web.relative_to(REPO)))

    total = checked + len(missing_source) + len(missing_png)
    if not args.quiet:
        print(f"{total} manifest entries across {len(SECTIONS)} sections; "
              f"{checked} fully checked")

    problems = [
        ("missing .excalidraw source", missing_source),
        ("source present, never rendered", missing_png),
        ("source committed after its .png — re-render", stale),
        ("no web copy", missing_web),
        ("web copy's bytes differ from the rendered .png", web_differs),
    ]
    failed = 0
    for label, items in problems:
        if items:
            failed += len(items)
            print(f"\n{label} ({len(items)}):")
            for item in items:
                print(f"  {item}")

    if unknown_history:
        print(f"\nno git history for {len(unknown_history)} source(s) — "
              f"freshness unproven, not assumed clean:")
        for item in unknown_history[:10]:
            print(f"  {item}")

    if failed:
        print(f"\n{failed} problem(s). Fix with:\n"
              f"  ./scripts/sync-diagrams.sh          # re-render stale sources\n"
              f"  node website/scripts/sync-diagrams.mjs   # copy to the website")
        return 1

    if not args.quiet:
        print("every manifest entry is rendered, synced, and current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
