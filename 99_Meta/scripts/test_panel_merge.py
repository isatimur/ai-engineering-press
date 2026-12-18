import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import panel_merge as pm


def _native(unit_id, dim, score, model, reasoning="r", evidence=None):
    return {
        "dim_name": dim,
        "unit_id": unit_id,
        "score_0_100": score,
        "label": pm._label_for(score),
        "reasoning": reasoning,
        "evidence_refs": evidence or [],
        "model": model,
        "cost_usd": 0.0,
        "derived": False,
    }


def _fake_run(run_id, model, *, p1, p2, voice, cost=0.01, snap="sha256:SAME"):
    slug = "chapter-1-demo"
    scores = []
    if p1 is not None:
        scores.append(_native(f"paragraph:{slug}#L1-L1", "humanness", p1, model,
                               reasoning=f"{model} on p1", evidence=[f"ev:{model}:p1"]))
    if p2 is not None:
        scores.append(_native(f"paragraph:{slug}#L2-L2", "humanness", p2, model,
                               reasoning=f"{model} on p2"))
    if voice is not None:
        scores.append(_native(f"chapter:{slug}", "voice", voice, model,
                               reasoning=f"{model} voice"))
    scores.append({
        "dim_name": "humanness", "unit_id": f"chapter:{slug}",
        "score_0_100": 999.0, "label": "strong", "reasoning": "rollup-noise",
        "evidence_refs": [], "model": "rollup", "cost_usd": 0.0, "derived": False,
    })
    scores.append({
        "dim_name": "voice", "unit_id": f"paragraph:{slug}#L1-L1",
        "score_0_100": 888.0, "label": "strong", "reasoning": "inherited",
        "evidence_refs": [], "model": model, "cost_usd": 0.0, "derived": True,
    })
    return {
        "run_id": run_id, "corpus_snapshot_hash": snap,
        "book_mash_version": "0.1.0", "dim_registry_version": "0.1.0",
        "total_cost_usd": cost, "status": "completed",
        "rollups": {"book": {"humanness": (p1 or 0), "voice": voice or 0}},
        "scores": scores,
    }


class TestMedian(unittest.TestCase):
    def setUp(self):
        self.runs = [
            _fake_run("run-a", "openrouter:x/deepseek-chat", p1=60, p2=70, voice=70),
            _fake_run("run-b", "openrouter:y/qwen-72b", p1=80, p2=None, voice=None),
            _fake_run("run-c", "openrouter:z/llama-70b", p1=100, p2=None, voice=90),
        ]
        self.merged = pm.merge_panel(self.runs)
        self.by_key = {(s["unit_id"], s["dim_name"]): s for s in self.merged["scores"]}

    def test_median_of_60_80_100_is_80(self):
        e = self.by_key[("paragraph:chapter-1-demo#L1-L1", "humanness")]
        self.assertEqual(e["score_0_100"], 80.0)
        self.assertEqual(e["label"], "strong")
        self.assertTrue(e["model"].startswith("panel-median:"))

    def test_single_voter_is_error(self):
        e = self.by_key[("paragraph:chapter-1-demo#L2-L2", "humanness")]
        self.assertIsNone(e["score_0_100"])
        self.assertEqual(e["label"], "error")
        self.assertIn("1/3 models scored", e["reasoning"])

    def test_two_of_three_voters_emit_median(self):
        e = self.by_key[("chapter:chapter-1-demo", "voice")]
        self.assertEqual(e["score_0_100"], 80.0)

    def test_rollup_and_derived_entries_ignored(self):
        for s in self.merged["scores"]:
            self.assertNotIn(s["score_0_100"], (999.0, 888.0))

    def test_evidence_union(self):
        e = self.by_key[("paragraph:chapter-1-demo#L1-L1", "humanness")]
        self.assertIn("ev:openrouter:x/deepseek-chat:p1", e["evidence_refs"])

    def test_model_field_lists_members(self):
        e = self.by_key[("paragraph:chapter-1-demo#L1-L1", "humanness")]
        self.assertIn("deepseek-chat", e["model"])
        self.assertIn("qwen-72b", e["model"])
        self.assertIn("llama-70b", e["model"])


class TestRollups(unittest.TestCase):
    def test_chapter_mean_and_book_mean(self):
        runs = [
            _fake_run("a", "openrouter:x/deepseek-chat", p1=60, p2=70, voice=70),
            _fake_run("b", "openrouter:y/qwen-72b", p1=80, p2=70, voice=90),
            _fake_run("c", "openrouter:z/llama-70b", p1=100, p2=70, voice=90),
        ]
        merged = pm.merge_panel(runs)
        rollups = pm.build_rollups(merged["scores"])
        chap = rollups["chapter:chapter-1-demo"]
        self.assertEqual(chap["humanness"], 75.0)
        self.assertEqual(chap["voice"], 90.0)
        self.assertEqual(chap["n_paragraphs"], 2)
        self.assertEqual(rollups["book"]["humanness"], 75.0)
        self.assertEqual(rollups["book"]["voice"], 90.0)

    def test_error_unit_excluded_from_rollup_mean(self):
        runs = [
            _fake_run("a", "openrouter:x/deepseek-chat", p1=80, p2=10, voice=80),
            _fake_run("b", "openrouter:y/qwen-72b", p1=80, p2=None, voice=80),
            _fake_run("c", "openrouter:z/llama-70b", p1=80, p2=None, voice=80),
        ]
        merged = pm.merge_panel(runs)
        rollups = pm.build_rollups(merged["scores"])
        self.assertEqual(rollups["chapter:chapter-1-demo"]["humanness"], 80.0)
        self.assertEqual(rollups["chapter:chapter-1-demo"]["n_paragraphs"], 2)


class TestOutputShapeForConsumer(unittest.TestCase):

    def setUp(self):
        self.runs = [
            _fake_run("a", "openrouter:x/deepseek-chat", p1=60, p2=70, voice=70),
            _fake_run("b", "openrouter:y/qwen-72b", p1=80, p2=70, voice=90),
            _fake_run("c", "openrouter:z/llama-70b", p1=100, p2=70, voice=90),
        ]
        self.merged = pm.merge_panel(self.runs)
        self.scores_json, self.run_json = pm.assemble_output(
            self.runs, self.merged, "panel-test"
        )

    def test_top_level_keys(self):
        for k in ("run_id", "corpus_snapshot_hash", "book_mash_version",
                  "dim_registry_version", "finished_at", "total_cost_usd",
                  "status", "rollups", "scores", "panel"):
            self.assertIn(k, self.scores_json, k)
        self.assertEqual(self.scores_json["status"], "completed")
        self.assertAlmostEqual(self.scores_json["total_cost_usd"], 0.03, places=6)
        self.assertEqual(self.scores_json["panel"]["member_runs"], ["a", "b", "c"])

    def test_run_json_status_completed(self):
        self.assertEqual(self.run_json["status"], "completed")

    def test_scores_entry_keys(self):
        for s in self.scores_json["scores"]:
            for k in ("dim_name", "unit_id", "score_0_100", "label",
                      "reasoning", "evidence_refs", "model"):
                self.assertIn(k, s, k)

    def test_rollups_book_and_chapter_keys(self):
        rl = self.scores_json["rollups"]
        self.assertIn("book", rl)
        self.assertIn("chapter:chapter-1-demo", rl)
        chap = rl["chapter:chapter-1-demo"]
        self.assertIn("voice", chap)
        self.assertIn("n_paragraphs", chap)

    def test_label_thresholds_match_consumer(self):
        self.assertEqual(pm._label_for(None), "error")
        self.assertEqual(pm._label_for(80), "strong")
        self.assertEqual(pm._label_for(79.9), "moderate")
        self.assertEqual(pm._label_for(50), "moderate")
        self.assertEqual(pm._label_for(49.9), "weak")
        self.assertEqual(pm._label_for(20), "weak")
        self.assertEqual(pm._label_for(19.9), "fail")

    def test_round_trips_through_json(self):
        s = json.dumps(self.scores_json)
        self.assertIsInstance(json.loads(s), dict)


class TestMismatchedSnapshotRejected(unittest.TestCase):
    def test_different_hash_raises(self):
        runs = [
            _fake_run("a", "openrouter:x/deepseek-chat", p1=60, p2=70, voice=70, snap="sha256:AAA"),
            _fake_run("b", "openrouter:y/qwen-72b", p1=80, p2=70, voice=90, snap="sha256:BBB"),
        ]
        merged = pm.merge_panel(runs)
        with self.assertRaises(ValueError):
            pm.assemble_output(runs, merged, "x")


class TestEndToEndOnDisk(unittest.TestCase):

    def test_build_judge_scores_consumes_output(self):
        runs = [
            _fake_run("a", "openrouter:x/deepseek-chat", p1=60, p2=70, voice=70),
            _fake_run("b", "openrouter:y/qwen-72b", p1=80, p2=70, voice=90),
            _fake_run("c", "openrouter:z/llama-70b", p1=100, p2=70, voice=90),
        ]
        with tempfile.TemporaryDirectory() as td:
            runs_dir = Path(td) / ".book-mash-runs"
            for r in runs:
                d = runs_dir / r["run_id"]
                d.mkdir(parents=True)
                (d / "scores.json").write_text(json.dumps(r))
                (d / "run.json").write_text(json.dumps(
                    {k: r[k] for k in ("run_id", "corpus_snapshot_hash", "status")}
                ))
            pm.run(["a", "b", "c"], "panel-1", 3, runs_dir, write=True)
            out = runs_dir / "panel-1"
            self.assertTrue((out / "scores.json").exists())
            self.assertTrue((out / "run.json").exists())

            try:
                import build_judge_scores as bjs
            except Exception as exc:  # pragma: no cover - import env issue
                self.skipTest(f"build_judge_scores import failed: {exc}")
            completed = bjs._completed_runs(runs_dir)
            names = {p.name for p in completed}
            self.assertIn("panel-1", names)
            self.assertEqual(bjs._label_for(80), pm._label_for(80))
            self.assertEqual(bjs._label_for(None), pm._label_for(None))


class TestAutoDetectOrdering(unittest.TestCase):

    def _write(self, runs_dir, name, *, finished_at, snap="sha256:SAME", panel=False):
        d = runs_dir / name
        d.mkdir(parents=True)
        model = "panel-median:a+b+c" if panel else "openrouter:x/deepseek-chat"
        (d / "scores.json").write_text(json.dumps(
            {"scores": [_native("paragraph:c#L1-L1", "humanness", 80, model)]}
        ))
        run = {
            "run_id": name,
            "status": "completed",
            "corpus_snapshot_hash": snap,
            "finished_at": finished_at,
        }
        if panel:
            run["panel"] = {"members": ["a", "b", "c"], "method": "median"}
        (d / "run.json").write_text(json.dumps(run))

    def test_newest_by_finished_at_and_panels_excluded(self):
        with tempfile.TemporaryDirectory() as td:
            runs_dir = Path(td) / ".book-mash-runs"
            self._write(runs_dir, "panel-3model-v5", finished_at="2026-07-16T07:00:00+00:00", panel=True)
            self._write(runs_dir, "2026-07-18-213054", finished_at="2026-07-18T21:30:00+00:00")
            self._write(runs_dir, "2026-07-18-192841", finished_at="2026-07-18T19:28:00+00:00")

            picked = pm.auto_detect_runs(runs_dir, 3)
            names = [p.name for p in picked]
            self.assertNotIn("panel-3model-v5", names)
            self.assertEqual(names[0], "2026-07-18-213054")
            self.assertEqual(names, ["2026-07-18-213054", "2026-07-18-192841"])

    def test_completed_runs_orders_by_finished_at(self):
        try:
            import build_judge_scores as bjs
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"build_judge_scores import failed: {exc}")
        with tempfile.TemporaryDirectory() as td:
            runs_dir = Path(td) / ".book-mash-runs"
            self._write(runs_dir, "panel-3model-v5", finished_at="2026-07-16T07:00:00+00:00", panel=True)
            self._write(runs_dir, "2026-07-18-213054", finished_at="2026-07-18T21:30:00+00:00")
            names = [p.name for p in bjs._completed_runs(runs_dir)]
            self.assertEqual(names[0], "2026-07-18-213054")


if __name__ == "__main__":
    unittest.main(verbosity=2)
