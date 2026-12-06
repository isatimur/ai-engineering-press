#!/usr/bin/env python3
"""One command for every quote-fidelity check, across both books.

Four separate invocations existed (ledger + prose, times two books). A check
that needs four commands and a memory of their flags is a check that stops
getting run, so this is the single entry point.

    python3 scripts/check_claims_integrity.py            # all four
    python3 scripts/check_claims_integrity.py --book 1   # just book 1
    python3 scripts/check_claims_integrity.py --strict   # prose misses fail too

MUST RUN LOCALLY: transcripts are gitignored, so in CI every check would pass
vacuously against an empty directory. See docs/ONGOING_SYNC_AND_JUDGING.md.

Exit 2 if any check CRASHES (traceback or unexpected exit code): a check that
did not run is not a pass. Crash outranks everything below.
Exit 1 if any ANCHOR fails to resolve — that is a hard defect. Prose misses are
reported but do not fail by default: a chapter legitimately differs from an ASR
transcript (the book prints "GPT-4" where the transcript has "GPD 4"), so prose
output is a reading list, not a gate. --strict overrides that.

Book 2 also has tiered gates (invariant, count, advisory):

    python3 scripts/check_claims_integrity.py --book 2 --gates
    python3 scripts/check_claims_integrity.py --book 2 --measure --write-baseline /tmp/b.json
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
_ANCHOR_DIR = _REPO / "99_Meta" / "scripts" / "anchor"

ALL_VERIFIERS = ["verify_ledger.py", "verify_artifact_anchors.py"]

BOOKS = {
    "1": {"ledger": "claims/Claims Ledger.md", "glob": "public/drafting/Chapter *.md",
          "verifier": list(ALL_VERIFIERS)},
    "2": {"ledger": "claims-2/Claims Ledger.md", "glob": "public/drafting-2/*.md",
          "verifier": list(ALL_VERIFIERS)},
    "3": {"ledger": "claims-3/Claims Ledger.md", "glob": "public/drafting-3/*.md",
          "verifier": list(ALL_VERIFIERS)},
}

# EVERY book runs EVERY verifier. Each one reads one anchor kind and is blind
# to the other: verify_ledger.py matches `**Anchor:**` + `**Quote:**`,
# verify_artifact_anchors.py matches `artifact anchor:`. A verifier that cannot
# parse an anchor reports "0 pairs, PASS" — so giving a book one verifier left
# the other kind checked by NOTHING, with a green tick. Book 3 cites talks as
# well as repository incidents (ADR-0003), and books 1 and 2 may carry an
# Artifact anchor, so neither direction of that hole may stay open.
# Value: (script path, working directory, builder of CLI args from the ledger path).
VERIFIERS = {
    "verify_ledger.py": (
        _ANCHOR_DIR / "verify_ledger.py", _ANCHOR_DIR,
        lambda ledger: ["--ledger", ledger, "--quiet"],
    ),
    "verify_artifact_anchors.py": (
        _REPO / "scripts" / "verify_artifact_anchors.py", _REPO,
        lambda ledger: ["--ledger", ledger, "--repo", "."],
    ),
}


def run(script: str, *args: str) -> tuple[int, str]:
    p = subprocess.run(
        [sys.executable, script, *args],
        cwd=_ANCHOR_DIR, capture_output=True, text=True,
    )
    return p.returncode, p.stdout + p.stderr


_CLAIM_RE = re.compile(r"^## \d+\)", re.M)


def count_claims(ledger: Path) -> int:
    """How many Claims a ledger records (headings `## N)`, as build_evidence.py reads them).

    Book 3's ledger once said "No Claims are recorded yet" while all twelve
    chapters were drafted. Every verifier checked zero anchors and passed, so
    the summary read "All anchors resolve." over nothing.
    """
    return len(_CLAIM_RE.findall(ledger.read_text(encoding="utf-8")))


_UNVERIFIABLE_RE = re.compile(r"(\d+)\s+unverifiable")


def count_unverifiable(out: str) -> int:
    """How many anchors the artifact verifier could not check at all.

    ADR-0003 forbids `unverifiable` from reading as a pass. The verifier exits
    0 on it, so without this the summary printed "All anchors resolve." over
    evidence nobody had read.
    """
    m = _UNVERIFIABLE_RE.search(out)
    return int(m.group(1)) if m else 0


def run_verifier(name: str, ledger: str) -> tuple[int, str]:
    script, cwd, build_args = VERIFIERS[name]
    p = subprocess.run(
        [sys.executable, str(script), *build_args(ledger)],
        cwd=cwd, capture_output=True, text=True,
    )
    return p.returncode, p.stdout + p.stderr


def crashed(rc: int, out: str, *, ok_codes: tuple[int, ...]) -> bool:
    """True when a check died instead of reporting a verdict.

    A crash and a real failure both exit 1 under Python, so the traceback is
    the tell. Any exit code outside `ok_codes` also counts: the verifiers use 1
    for "anchor does not resolve" and 2 for environment errors; the prose check
    runs with no ceiling, so for it only 0 is a verdict.
    """
    return "Traceback (most recent call last)" in out or rc not in ok_codes


# ---------------------------------------------------------------------------
# Book 2 tiered gates (docs/designs/book-loop.md, "Stage 0").
#
# The code owns each gate's argv and tier; scripts/book2_baseline.json holds
# only the ceilings of the count gates. D4: a gate that does not run is a
# failed gate, in every tier — a crash, an empty input, a missing COUNT= line,
# or a count gate with no ceiling all fail.
# ---------------------------------------------------------------------------
_A = "99_Meta/scripts/anchor/"
_G2 = "public/drafting-2/*.md"
_L2 = "claims-2/Claims Ledger.md"
BASELINE = _REPO / "scripts" / "book2_baseline.json"

# (name, script, argv, tier, input). "{R}" is the report dir, "{SINCE}" the
# revision the dropped-quotes gate compares against.
BOOK2_GATES: list[tuple[str, str, list[str], str, str]] = [
    ("ledger anchors", _A + "verify_ledger.py", ["--ledger", _L2, "--quiet"], "invariant", "ledger"),
    ("artifact anchors", "scripts/verify_artifact_anchors.py", ["--ledger", _L2, "--repo", "."],
     "invariant", "ledger"),
    ("prose quotes verbatim", _A + "verify_prose_quotes.py",
     ["--glob", _G2, "--report", "{R}/prose.json", "--count"], "count", "glob"),
    ("quote speakers", _A + "check_quote_speakers.py", ["--glob", _G2, "--strict"], "invariant", "glob"),
    ("title as speech", _A + "check_title_quotes.py", ["--glob", _G2, "--strict"], "invariant", "glob"),
    ("credited but unmatched", _A + "check_credited_unmatched.py", ["--glob", _G2, "--strict"],
     "invariant", "glob"),
    ("agenda quotes", _A + "check_agenda_quotes.py", ["--ledger", "claims-2", "--count"], "count", "ledger"),
    ("label quotes", _A + "check_label_quotes.py", ["--ledger", "claims-2", "--count"], "count", "ledger"),
    ("questioner quotes", _A + "check_questioner_quotes.py", ["--ledger", "claims-2", "--count"],
     "count", "ledger"),
    ("time-bound evidence", _A + "check_time_bound_evidence.py", ["--ledger", "claims-2", "--count"],
     "count", "ledger"),
    ("truncated negation", _A + "check_truncated_negation.py", ["--ledger", "claims-2", "--count"],
     "count", "ledger"),
    ("support levels", _A + "check_support_levels.py", ["--ledger", "claims-2", "--count"],
     "advisory", "ledger"),
    ("dropped quotes", _A + "check_dropped_quotes_in_prose.py",
     ["--book", "2", "--since", "{SINCE}", "--count"], "advisory", "glob"),
]

_COUNT_RE = re.compile(r"^COUNT=(\d+)$")


def parse_count(out: str) -> int | None:
    """The gate's COUNT=<n>, which must be its last non-empty line."""
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    m = _COUNT_RE.match(lines[-1]) if lines else None
    return int(m.group(1)) if m else None


def run_gate(script: str, argv: list[str]) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(_REPO / script), *argv],
                       cwd=_REPO, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def input_present(kind: str) -> bool:
    if kind == "glob":
        return any(_REPO.glob(_G2))
    ledger = _REPO / _L2
    return ledger.exists() and count_claims(ledger) > 0


def judge_gate(tier: str, rc: int, out: str, ceiling: int | None, *,
               measure: bool, artifact: bool = False) -> tuple[str, int | None]:
    """Return (status, count). Status is `pass` or the reason it failed."""
    if tier == "invariant":
        if crashed(rc, out, ok_codes=(0, 1)):
            return "crash", None
        # --measure reports a red invariant but does not fail on it: the author
        # must see it on day 0, and it says nothing about the count ceilings.
        verdict = "unverifiable" if (artifact and count_unverifiable(out)) else (
            "pass" if rc == 0 else "fail")
        if measure and verdict != "pass":
            verdict += " (ignored by --measure)"
        return verdict, None
    if crashed(rc, out, ok_codes=(0,)):
        return "crash", None
    count = parse_count(out)
    if count is None:
        return "no-count", None
    if tier == "advisory" or measure:
        return "pass", count
    if ceiling is None:
        return "no-ceiling", count
    return ("pass" if count <= ceiling else "over-ceiling"), count


def _git(*args: str) -> str:
    p = subprocess.run(["git", *args], cwd=_REPO, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def run_book2_gates(*, measure: bool, report_dir: Path, since: str) -> tuple[int, dict]:
    ceilings: dict[str, int] = {}
    if not measure:
        if BASELINE.exists():
            ceilings = json.loads(BASELINE.read_text()).get("ceilings", {})
        else:
            print(f"[gates] no baseline at {BASELINE}; every count gate fails. "
                  "Create one with --measure --write-baseline.")
    since_sha = _git("rev-parse", "--verify", since + "^{commit}") or since
    results: dict[str, dict] = {}
    outputs: dict[str, str] = {}
    for name, script, argv, tier, kind in BOOK2_GATES:
        argv = [a.replace("{R}", str(report_dir)).replace("{SINCE}", since_sha) for a in argv]
        if not input_present(kind):
            status, count, rc = "empty-input", None, None
        else:
            rc, out = run_gate(script, argv)
            outputs[name] = out
            status, count = judge_gate(tier, rc, out, ceilings.get(name), measure=measure,
                                       artifact=(name == "artifact anchors"))
        results[name] = {"tier": tier, "status": status, "count": count,
                         "ceiling": ceilings.get(name), "rc": rc}
        shown = "" if count is None else f" COUNT={count}"
        cap = "" if tier != "count" or measure else f" (ceiling {ceilings.get(name)})"
        print(f"  [{tier:9}] {name:24} {status}{shown}{cap}")
        if status != "pass":
            print("    " + "\n    ".join(outputs.get(name, "").rstrip().splitlines()[-8:]))
    failed = [n for n, r in results.items()
              if r["status"] != "pass" and not r["status"].endswith("(ignored by --measure)")]
    return (1 if failed else 0), {"gates": results, "outputs": outputs}


def gates_main(args: argparse.Namespace) -> int:
    report_dir = Path(args.report_dir) if args.report_dir else Path(tempfile.mkdtemp(prefix="gates-"))
    report_dir.mkdir(parents=True, exist_ok=True)
    mode = "measure" if args.measure else "gates"
    print(f"[gates] book 2 · mode {mode} · reports in {report_dir}")
    rc, res = run_book2_gates(measure=args.measure, report_dir=report_dir, since=args.since)

    metrics = None
    prose = report_dir / "prose.json"
    if prose.exists():
        import book2_metrics
        failing = book2_metrics.verify_failures(res["outputs"].get("ledger anchors", ""))
        metrics = book2_metrics.measure(_REPO, json.loads(prose.read_text()), failing,
                                        book2_metrics.load_exempt(BASELINE))
        print(f"[gates] metrics: unmatched {metrics['unmatched_quotes']} · bare sections "
              f"{metrics['bare_sections']}/{metrics['sections']} "
              f"({metrics['exempt_sections']} exempt) · D2 Claims in use "
              f"{metrics['d2_claims_in_use']}")
        unknown = {n: c["unknown_exempt"] for n, c in metrics["chapters"].items()
                   if c["unknown_exempt"]}
        if unknown:
            print(f"[gates] WARNING: exempt headings that match no section: {unknown}")
    commit = _git("rev-parse", "HEAD")
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"commit": commit, "mode": mode, "gates": res["gates"], "metrics": metrics},
            indent=2, ensure_ascii=False))
    if args.measure and args.write_baseline:
        if rc:
            print("[gates] NOT writing a baseline: a gate did not run, so its number means nothing.")
        else:
            ceilings = {n: r["count"] for n, r in res["gates"].items() if r["tier"] == "count"}
            draft = {"measured": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "commit": commit, "ceilings": ceilings}
            # The exempt list is a human decision, not a measurement: carry it over.
            import book2_metrics
            exempt = book2_metrics.load_exempt(BASELINE)
            if exempt:
                draft["exempt_sections"] = exempt
            Path(args.write_baseline).write_text(json.dumps(draft, indent=2,
                                                            ensure_ascii=False) + "\n")
            print(f"[gates] draft baseline written to {args.write_baseline}. Read it, then commit "
                  f"it as {BASELINE.relative_to(_REPO)}.")
    print("[gates] FAIL" if rc else "[gates] PASS")
    return rc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", choices=["1", "2", "3"], default=None)
    ap.add_argument("--strict", action="store_true",
                    help="also fail on unmatched prose quotes")
    ap.add_argument("--gates", action="store_true",
                    help="book 2 only: run the tiered gates against scripts/book2_baseline.json")
    ap.add_argument("--measure", action="store_true",
                    help="book 2 only: run every gate with no ceiling and no invariant verdict; "
                         "still fails when a gate does not run")
    ap.add_argument("--write-baseline", metavar="PATH",
                    help="with --measure: write a draft baseline of the count gates")
    ap.add_argument("--report-dir", metavar="DIR", help="where gate reports go (default: temp dir)")
    ap.add_argument("--json", metavar="PATH", help="write the gate results and metrics as JSON")
    ap.add_argument("--since", default="origin/main",
                    help="revision for the dropped-quotes gate (default: origin/main)")
    args = ap.parse_args()

    if args.gates or args.measure:
        if args.book != "2":
            ap.error("--gates and --measure need --book 2")
        return gates_main(args)

    books = [args.book] if args.book else ["1", "2", "3"]
    anchor_fail = False
    crashes: list[str] = []
    unverifiable = 0
    prose_misses = 0
    summary: list[str] = []

    empty: list[str] = []
    for b in books:
        cfg = BOOKS[b]
        if count_claims(_REPO / cfg["ledger"]) == 0:
            empty.append(b)
        for verifier in cfg["verifier"]:
            print(f"\n{'=' * 62}\nBOOK {b} — anchors ({verifier})\n{'=' * 62}")
            rc, out = run_verifier(verifier, cfg["ledger"])
            print(out.rstrip())
            resolved = next(
                (ln for ln in out.splitlines() if "resolved" in ln or "checked" in ln), "")
            summary.append(
                f"book {b} anchors ({verifier}): "
                f"{resolved.replace('[verify] ', '') or 'see above'}")
            unverifiable += count_unverifiable(out)
            if crashed(rc, out, ok_codes=(0, 1)):
                crashes.append(f"book {b} anchors ({verifier}) exit {rc}")
            elif rc != 0:
                anchor_fail = True

        print(f"\n{'=' * 62}\nBOOK {b} — prose quotes\n{'=' * 62}")
        rc2, out2 = run("verify_prose_quotes.py", "--glob", cfg["glob"])
        print(out2.rstrip())
        if crashed(rc2, out2, ok_codes=(0,)):
            crashes.append(f"book {b} prose quotes exit {rc2}")
        vb = next((ln for ln in out2.splitlines() if "verbatim in a transcript" in ln), "")
        summary.append(f"book {b} prose:   {vb.replace('[prose] ', '') or 'see above'}")
        for line in out2.splitlines():
            if line.startswith("UNMATCHED"):
                try:
                    prose_misses += int(line.split("(")[1].split(")")[0])
                except (IndexError, ValueError):
                    pass

    print(f"\n{'=' * 62}\nSUMMARY\n{'=' * 62}")
    for s in summary:
        print(f"  {s}")

    if unverifiable:
        print(f"  {unverifiable} anchor(s) UNVERIFIABLE — evidence gone or history "
              f"incomplete. Not a pass (ADR-0003).")

    if crashes:
        print("\nCRASHED — a check died without giving a verdict, so nothing here is a pass:")
        for c in crashes:
            print(f"  {c}")
        return 2
    if anchor_fail:
        print("\nFAIL — an anchor does not resolve to its quote. That is a hard defect.")
        return 1
    if empty:
        print(f"\nEMPTY — the ledger for book(s) {', '.join(empty)} records no claims, "
              "so every verifier checked nothing. That is not a pass.")
        return 1
    if unverifiable:
        print(f"\nEvery anchor that COULD be checked resolves. {unverifiable} could not "
              f"be checked at all — read the list above before calling this clean.")
    else:
        print("\nAll anchors resolve.")
    if prose_misses:
        print(f"{prose_misses} prose span(s) unmatched — review, not necessarily defects "
              "(talk titles, author framing, and ASR corrections all land here).")
        if args.strict:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
