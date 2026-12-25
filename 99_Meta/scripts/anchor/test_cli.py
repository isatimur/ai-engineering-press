import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cli import extract_video_id

ANCHOR_DIR = Path(__file__).parent
TESTDATA = ANCHOR_DIR / "testdata"


class TestExtractVideoId(unittest.TestCase):
    def test_bare_11_char_id(self):
        self.assertEqual(extract_video_id("_-oIuRH4oGA"), "_-oIuRH4oGA")

    def test_wikilink_target(self):
        self.assertEqual(
            extract_video_id("206-kDEvo2__Ijg-from-copilot-to-colleague-joel-hron"),
            "kDEvo2__Ijg",
        )

    def test_full_wikilink_with_brackets_and_label(self):
        self.assertEqual(
            extract_video_id("[[003-XNtkiQJ49Ps-agents-need-more-than-a-chat|#3 — Jacob]]"),
            "XNtkiQJ49Ps",
        )

    def test_wikilink_target_no_slug(self):
        self.assertEqual(extract_video_id("206-kDEvo2__Ijg"), "kDEvo2__Ijg")

    def test_unparseable_raises(self):
        with self.assertRaises(ValueError):
            extract_video_id("not a video reference")


class TestCli(unittest.TestCase):
    def test_cli_prints_anchor_json(self):
        result = subprocess.run(
            [sys.executable, "cli.py", "testvid0001", "from helpfulness to productive",
             "--transcripts", "testdata"],
            cwd=ANCHOR_DIR, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["confidence"], "high")
        self.assertEqual(data["video_id"], "testvid0001")
        self.assertIn("productive", data["quote"])

    def test_cli_quotes_the_original_captions_over_the_back_translation(self):
        fixture = (TESTDATA / "testvid0001.en.vtt").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "testvid0001.en.vtt").write_text(fixture.replace("shifted", "drifted"))
            (Path(tmp) / "testvid0001.en-orig.vtt").write_text(fixture)
            result = subprocess.run(
                [sys.executable, "cli.py", "testvid0001", "north star has shifted from helpfulness",
                 "--transcripts", tmp],
                cwd=ANCHOR_DIR, capture_output=True, text=True,
            )
        self.assertIn("shifted", json.loads(result.stdout)["quote"])

    def test_cli_missing_transcript_reports_error(self):
        result = subprocess.run(
            [sys.executable, "cli.py", "nosuchvid01", "anything",
             "--transcripts", "testdata"],
            cwd=ANCHOR_DIR, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        self.assertIn("error", data)

    def test_cli_malformed_video_ref_reports_error(self):
        result = subprocess.run(
            [sys.executable, "cli.py", "not-a-real-ref", "anything", "--transcripts", "testdata"],
            cwd=ANCHOR_DIR, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        self.assertIn("error", data)
        self.assertEqual(data["video_id"], "not-a-real-ref")


    def test_cli_accepts_video_id_starting_with_dash(self):
        result = subprocess.run(
            [sys.executable, "cli.py", "-estvid0002", "the north star",
             "--transcripts", "testdata"],
            cwd=ANCHOR_DIR, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["video_id"], "-estvid0002")
        self.assertEqual(data["confidence"], "high")


    def test_cli_markdown_emits_ledger_block(self):
        result = subprocess.run(
            [sys.executable, "cli.py", "--markdown", "testvid0001", "the north star",
             "--transcripts", "testdata"],
            cwd=ANCHOR_DIR, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.rstrip("\n").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("    - **Anchor:** `testvid0001` "), lines[0])
        self.assertIn("\u2192", lines[0])
        self.assertIn("confidence: high", lines[0])
        self.assertTrue(lines[1].startswith('    - **Quote:** "'), lines[1])


if __name__ == "__main__":
    unittest.main()
