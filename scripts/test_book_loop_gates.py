#!/usr/bin/env python3
"""Book 2 tiered gates fail closed (docs/designs/book-loop.md, G4 and D4).

Each test fakes one gate's result and asserts the runner's verdict. The clean
run is the control: if it fails, every other test proves nothing.

    python3 scripts/test_book_loop_gates.py
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import book2_metrics as bm  # noqa: E402
import check_claims_integrity as cci  # noqa: E402

TRACEBACK = 'Traceback (most recent call last):\n  File "x.py"\nValueError: boom\n'
COUNT_GATES = [g[0] for g in cci.BOOK2_GATES if g[3] == "count"]
CEILINGS = {name: 5 for name in COUNT_GATES}


def fake_runner(overrides: dict[str, tuple[int, str]]):
    def run(script: str, argv: list[str]) -> tuple[int, str]:
        for name, s, *_ in cci.BOOK2_GATES:
            if s == script and name in overrides:
                return overrides[name]
        tier = next(g[3] for g in cci.BOOK2_GATES if g[1] == script)
        return (0, "ok\n") if tier == "invariant" else (0, "report\nCOUNT=3\n")
    return run


def run_gates(overrides=None, *, ceilings=CEILINGS, measure=False, inputs=True):
    with tempfile.TemporaryDirectory() as d:
        base = Path(d) / "baseline.json"
        if ceilings is not None:
            base.write_text(json.dumps({"measured": "x", "commit": "x", "ceilings": ceilings}))
        with mock.patch.object(cci, "BASELINE", base), \
             mock.patch.object(cci, "run_gate", fake_runner(overrides or {})), \
             mock.patch.object(cci, "input_present", lambda kind: inputs), \
             contextlib.redirect_stdout(io.StringIO()):
            return cci.run_book2_gates(measure=measure, report_dir=Path(d), since="HEAD")


class TieredGates(unittest.TestCase):
    def test_clean_run_passes(self):
        rc, res = run_gates()
        self.assertEqual(rc, 0, res["gates"])

    def test_invariant_failure_fails(self):
        rc, res = run_gates({"quote speakers": (1, "2 misattribution candidate(s)\n")})
        self.assertEqual(rc, 1)
        self.assertEqual(res["gates"]["quote speakers"]["status"], "fail")

    def test_crash_fails_in_every_tier(self):
        for name in ("ledger anchors", "agenda quotes", "support levels"):
            with self.subTest(name=name):
                rc, res = run_gates({name: (1, TRACEBACK)})
                self.assertEqual(rc, 1)
                self.assertEqual(res["gates"][name]["status"], "crash")

    def test_traceback_with_exit_0_is_a_crash(self):
        rc, _ = run_gates({"label quotes": (0, TRACEBACK + "COUNT=0\n")})
        self.assertEqual(rc, 1)

    def test_missing_count_line_fails_count_and_advisory(self):
        for name in ("prose quotes verbatim", "dropped quotes"):
            with self.subTest(name=name):
                rc, res = run_gates({name: (0, "book 2: no ledger at x — skipped\n")})
                self.assertEqual(rc, 1)
                self.assertEqual(res["gates"][name]["status"], "no-count")

    def test_count_must_be_the_last_line(self):
        rc, _ = run_gates({"agenda quotes": (0, "COUNT=1\ntrailing text\n")})
        self.assertEqual(rc, 1)

    def test_count_above_ceiling_fails_and_at_ceiling_passes(self):
        rc, res = run_gates({"agenda quotes": (0, "COUNT=6\n")})
        self.assertEqual(res["gates"]["agenda quotes"]["status"], "over-ceiling")
        self.assertEqual(rc, 1)
        rc, _ = run_gates({"agenda quotes": (0, "COUNT=5\n")})
        self.assertEqual(rc, 0)

    def test_count_gate_without_ceiling_fails(self):
        ceilings = dict(CEILINGS)
        del ceilings["truncated negation"]
        rc, res = run_gates(ceilings=ceilings)
        self.assertEqual(rc, 1)
        self.assertEqual(res["gates"]["truncated negation"]["status"], "no-ceiling")

    def test_missing_baseline_fails_every_count_gate(self):
        rc, res = run_gates(ceilings=None)
        self.assertEqual(rc, 1)
        self.assertTrue(all(res["gates"][n]["status"] == "no-ceiling" for n in COUNT_GATES))

    def test_advisory_count_has_no_ceiling(self):
        rc, _ = run_gates({"support levels": (0, "COUNT=999\n")})
        self.assertEqual(rc, 0)

    def test_empty_input_fails(self):
        rc, res = run_gates(inputs=False)
        self.assertEqual(rc, 1)
        self.assertTrue(all(r["status"] == "empty-input" for r in res["gates"].values()))

    def test_unverifiable_artifact_anchor_fails(self):
        rc, res = run_gates({"artifact anchors": (0, "1 unverifiable\n")})
        self.assertEqual(rc, 1)
        self.assertEqual(res["gates"]["artifact anchors"]["status"], "unverifiable")

    def test_measure_ignores_ceilings_and_reports_red_invariants(self):
        rc, res = run_gates({"agenda quotes": (0, "COUNT=99\n"),
                             "quote speakers": (1, "2 candidates\n")},
                            ceilings=None, measure=True)
        self.assertEqual(rc, 0)
        self.assertEqual(res["gates"]["agenda quotes"]["count"], 99)
        self.assertIn("fail", res["gates"]["quote speakers"]["status"])

    def test_measure_still_fails_when_a_gate_does_not_run(self):
        rc, _ = run_gates({"agenda quotes": (1, TRACEBACK)}, measure=True, ceilings=None)
        self.assertEqual(rc, 1)
        rc, _ = run_gates({"agenda quotes": (0, "no count\n")}, measure=True, ceilings=None)
        self.assertEqual(rc, 1)


LEDGER = """# Claims Ledger

## 1) Anchored and moderate
- **Support level:** moderate.
- **Candidate chapters:** 3, 12, ch. 9
    - **Anchor:** `AAAAAAAAAAA` 00:00:01.000 → 00:00:05.000 · confidence: high
    - **Quote:** "the words that were said"

## 2) No anchors
- **Support level:** strong
- **Candidate chapters:** 3

## 3) No support level
- **Candidate chapters:** 3
    - **Anchor:** `BBBBBBBBBBB` 00:00:01.000 → 00:00:05.000 · confidence: high
    - **Quote:** "other words that were said"

## 4) Anchor line without confidence
- **Support level:** strong
- **Candidate chapters:** 3
    - **Anchor:** `CCCCCCCCCCC` 00:00:01.000 → 00:00:05.000
    - **Quote:** "words with no confidence field"
"""

CHAPTER = """# Chapter 3 — Test

Intro text before any heading belongs to no section.

## Anchored section
As one speaker put it, "the words that were said here today".

## Bare section
No quote at all.

## Empty section

```
## not a heading inside a fence
```
"""


class Metrics(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "claims-2").mkdir()
        (root / "claims-2" / "Claims Ledger.md").write_text(LEDGER)
        (root / "public" / "drafting-2").mkdir(parents=True)
        (root / "public" / "drafting-2" / "Chapter 3 — Test.md").write_text(CHAPTER)
        self.root = root
        self.claims = {c.number: c for c in bm.parse_claims(root / "claims-2" / "Claims Ledger.md")}

    def tearDown(self):
        self.tmp.cleanup()

    def test_candidate_set_is_whole_integers_1_to_8(self):
        self.assertEqual(self.claims[1].candidates, {3})

    def test_every_claim_block_is_kept(self):
        self.assertEqual(sorted(self.claims), [1, 2, 3, 4])

    def test_d2(self):
        self.assertTrue(bm.meets_d2(self.claims[1], set()))
        self.assertFalse(bm.meets_d2(self.claims[2], set()), "anchorless Claim")
        self.assertFalse(bm.meets_d2(self.claims[3], set()), "no Support level")
        self.assertFalse(bm.meets_d2(self.claims[4], set()), "anchor build_evidence would drop")
        line = self.claims[1].anchors[0][2]
        self.assertFalse(bm.meets_d2(self.claims[1], {line}), "a failing pair")

    def test_verify_failures_reads_line_numbers(self):
        out = "FAILURES (1):\n  L42 AAAAAAAAAAA: quote NOT FOUND (confidence=low)\n"
        self.assertEqual(bm.verify_failures(out), {42})

    def test_sections_skip_preamble_empty_bodies_and_fences(self):
        heads = [s.heading for s in bm.split_sections(CHAPTER)]
        self.assertEqual(heads, ["Anchored section", "Bare section", "Empty section"])

    def test_anchored_needs_a_matched_quote_from_a_backing_talk(self):
        report = [{"file": "Chapter 3 — Test.md", "line": 6, "quote": "x",
                   "matched": True, "video_ids": ["AAAAAAAAAAA"]}]
        m = bm.measure(self.root, report)
        flags = {s["heading"]: s["anchored"] for s in m["chapters"]["Chapter 3 — Test.md"]["sections"]}
        self.assertEqual(flags["Anchored section"], True)
        self.assertEqual(flags["Bare section"], False)
        report[0]["video_ids"] = ["ZZZZZZZZZZZ"]
        self.assertEqual(bm.measure(self.root, report)["bare_sections"], 3)

    def test_exempt_section_is_never_bare(self):
        exempt = {"Chapter 3 — Test.md": ["Bare section", "No such heading"]}
        m = bm.measure(self.root, [], exempt=exempt)
        ch = m["chapters"]["Chapter 3 — Test.md"]
        self.assertEqual(m["exempt_sections"], 1)
        self.assertEqual(m["bare_sections"], 2, "Anchored and Empty stay bare with no report")
        self.assertEqual(ch["unknown_exempt"], ["No such heading"])

    def test_load_exempt_missing_file_is_empty(self):
        self.assertEqual(bm.load_exempt(self.root / "nope.json"), {})

    def test_ratchet(self):
        report = [{"file": "Chapter 3 — Test.md", "line": 6, "quote": "x",
                   "matched": True, "video_ids": ["AAAAAAAAAAA"]}]
        before = bm.measure(self.root, report)
        ok, _ = bm.compare(before, before)
        self.assertTrue(ok)
        worse = json.loads(json.dumps(before))
        worse["bare_sections"] += 1
        self.assertFalse(bm.compare(before, worse)[0])
        shorter = json.loads(json.dumps(before))
        shorter["chapters"]["Chapter 3 — Test.md"]["words"] = int(before["chapters"][
            "Chapter 3 — Test.md"]["words"] * 0.94)
        self.assertFalse(bm.compare(before, shorter)[0], "a 6% word drop")


AGENDA_LEDGER = """# Claims Ledger

## 1) A Claim whose quote announces the talk instead of arguing
- **Support level:** moderate
- **Candidate chapters:** 1
    - **Anchor:** `AAAAAAAAAAA` 00:00:01.000 → 00:00:05.000 · confidence: high
    - **Quote:** "I'm going to talk about evals with you today"
"""


class EndToEnd(unittest.TestCase):
    """The real runner and the real gate scripts, run as subprocesses in a copy.

    The mocked tests above prove the judging logic. These prove the wiring:
    argv, cwd, repo-root discovery from each script's own location, and the
    COUNT= contract, on a tree where the failure is known in advance.
    """

    REPO = Path(__file__).resolve().parents[1]

    def build(self, ceilings: dict) -> Path:
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
        for rel in ("scripts/check_claims_integrity.py", "scripts/book2_metrics.py",
                    "scripts/verify_artifact_anchors.py"):
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(self.REPO / rel, tmp / rel)
        shutil.copytree(self.REPO / "99_Meta/scripts/anchor", tmp / "99_Meta/scripts/anchor",
                        ignore=ignore)
        (tmp / "claims-2").mkdir()
        (tmp / "claims-2" / "Claims Ledger.md").write_text(AGENDA_LEDGER)
        (tmp / "scripts" / "book2_baseline.json").write_text(
            json.dumps({"measured": "x", "commit": "x", "ceilings": ceilings}))
        return tmp

    def run_gates(self, tmp: Path) -> dict:
        out = tmp / "gates.json"
        subprocess.run([sys.executable, str(tmp / "scripts/check_claims_integrity.py"),
                        "--book", "2", "--gates", "--json", str(out), "--since", "HEAD"],
                       cwd=tmp, capture_output=True, text=True, timeout=300,
                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        return json.loads(out.read_text())["gates"]

    def test_agenda_quote_over_ceiling_fails_and_at_ceiling_passes(self):
        zero = {name: 0 for name in COUNT_GATES}
        gates = self.run_gates(self.build(zero))
        self.assertEqual(gates["agenda quotes"]["count"], 1)
        self.assertEqual(gates["agenda quotes"]["status"], "over-ceiling")
        gates = self.run_gates(self.build({**zero, "agenda quotes": 1}))
        self.assertEqual(gates["agenda quotes"]["status"], "pass")

    def test_missing_chapters_fail_every_glob_gate(self):
        gates = self.run_gates(self.build({name: 0 for name in COUNT_GATES}))
        for name, _, _, _, kind in cci.BOOK2_GATES:
            if kind == "glob":
                with self.subTest(gate=name):
                    self.assertEqual(gates[name]["status"], "empty-input")


if __name__ == "__main__":
    unittest.main()
