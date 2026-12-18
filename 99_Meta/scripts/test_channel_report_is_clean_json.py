import importlib.util
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "update_ai_engineer_channel.py"


def load():
    spec = importlib.util.spec_from_file_location("uaec", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ReportStreamCase(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = load()
        self.withdrawn = self.mod.withdrawn_video_ids()
        self.assertTrue(self.withdrawn,
                        "withdrawn-videos.md lists nobody, so this suite proves nothing")

    def test_withdrawal_notice_does_not_touch_stdout(self):
        rows = [{"id": "aaaaaaaaaaa", "playlist_index": 1, "title": "t",
                 "webpage_url": "u"}]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.mod.normalize_inventory(rows, {})
        self.assertEqual(out.getvalue(), "",
                         f"stdout must stay empty, got: {out.getvalue()!r}")
        self.assertIn("withdrawn at speaker request", err.getvalue())

    def test_a_withdrawn_id_is_not_reported_missing(self):
        vid = sorted(self.withdrawn)[0]
        rows = [{"id": vid, "playlist_index": 1, "title": "t", "webpage_url": "u"}]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            _, missing = self.mod.normalize_inventory(rows, {})
        self.assertEqual(missing, [])

    def test_stdout_capture_of_the_notice_would_break_jq(self):
        contaminated = ("[channel] 2 video(s) withdrawn at speaker request\n"
                        + json.dumps({"missing_count": 61}))
        with self.assertRaises(json.JSONDecodeError):
            json.loads(contaminated)
        json.loads(json.dumps({"missing_count": 61}))


if __name__ == "__main__":
    unittest.main()
