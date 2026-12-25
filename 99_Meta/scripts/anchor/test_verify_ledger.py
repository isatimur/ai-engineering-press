import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import verify_ledger

RAW = Path(__file__).parent / "testdata"
SPOKEN = "north star has shifted from helpfulness to productive"
ANCHOR = "    - **Anchor:** `testvid0001` {start} {arrow} 00:00:05.000 · confidence: high"


def entry(quote=SPOKEN, start="00:00:01.200", arrow="→"):
    return f'## 1) A claim\n{ANCHOR.format(start=start, arrow=arrow)}\n    - **Quote:** "{quote}"\n'


def verify(ledger_text, raw=RAW):
    with tempfile.TemporaryDirectory() as tmp:
        ledger = Path(tmp) / "Claims Ledger.md"
        ledger.write_text(ledger_text, encoding="utf-8")
        argv = ["verify_ledger.py", "--ledger", str(ledger), "--transcripts", str(raw), "--quiet"]
        out = io.StringIO()
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            code = verify_ledger.main()
    return code, out.getvalue()


class TestVerifyLedger(unittest.TestCase):
    def assertFails(self, ledger_text, reason, raw=RAW):
        code, out = verify(ledger_text, raw)
        self.assertEqual(code, 1, out)
        self.assertIn(reason, out)

    def test_exact_quote_at_its_time_passes(self):
        code, out = verify(entry())
        self.assertEqual(code, 0, out)
        self.assertIn("resolved 1/1", out)

    def test_case_and_punctuation_do_not_matter(self):
        self.assertEqual(verify(entry("North star has — shifted, from helpfulness."))[0], 0)

    def test_ascii_arrow_is_read(self):
        code, out = verify(entry(arrow="->"))
        self.assertEqual(code, 0, out)
        self.assertIn("resolved 1/1", out)

    def test_one_changed_word_fails(self):
        self.assertFails(entry(SPOKEN.replace("shifted", "never")), "NOT FOUND word for word")

    def test_one_dropped_word_fails(self):
        self.assertFails(entry(SPOKEN.replace("shifted ", "")), "NOT FOUND word for word")

    def test_small_time_drift_passes(self):
        self.assertEqual(verify(entry(start="00:00:09.000"))[0], 0)

    def test_moved_timestamp_fails(self):
        self.assertFails(entry(start="00:05:00.000"), "spoken at 00:00:01.200")

    def test_empty_ledger_fails(self):
        self.assertFails("# Claims Ledger\n", "nothing was checked")

    def test_malformed_anchor_fails(self):
        self.assertFails(entry() + entry(start="1:20"), "L5: anchor line does not parse")

    def test_anchor_without_a_quote_fails(self):
        lonely = "## 2) Another\n" + ANCHOR.format(start="00:00:01.200", arrow="→") + "\n"
        self.assertFails(entry() + lonely, "L5 testvid0001: anchor has no readable quote")

    def test_quote_with_trailing_text_is_not_silently_dropped(self):
        self.assertFails(entry() + entry().rstrip() + " (paraphrased)\n", "no readable quote")

    def test_missing_transcript_fails(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertFails(entry(), "no transcript on disk", Path(empty))

    def test_only_the_original_captions_can_hold_the_quote(self):
        fixture = (RAW / "testvid0001.en.vtt").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)
            (raw / "testvid0001.en.vtt").write_text(fixture.replace("shifted", "drifted"))
            (raw / "testvid0001.en-orig.vtt").write_text(fixture)
            self.assertEqual(verify(entry(), raw)[0], 0)
            back_translated = entry(SPOKEN.replace("shifted", "drifted"))
            self.assertFails(back_translated, "NOT FOUND word for word", raw)


if __name__ == "__main__":
    unittest.main()
