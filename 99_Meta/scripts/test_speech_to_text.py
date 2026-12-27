import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import speech_to_text as stt  # noqa: E402


def timed(text):
    return [(word, i * 0.5, i * 0.5 + 0.4) for i, word in enumerate(text.split())]


class Segments(unittest.TestCase):
    def test_a_sentence_ends_a_segment(self):
        self.assertEqual([s["text"] for s in stt.into_segments(timed("We ship. Then we read."))],
                         ["We ship.", "Then we read."])

    def test_a_long_sentence_is_split_and_loses_no_word(self):
        words = timed("word " * 40)
        segments = stt.into_segments(words)
        self.assertEqual(sum(len(s["words"]) for s in segments), 40)
        self.assertLessEqual(max(len(s["words"]) for s in segments), stt.MAX_SEGMENT_WORDS)

    def test_times_survive(self):
        segment = stt.into_segments(timed("one two"))[0]
        self.assertEqual((segment["start"], segment["end"], segment["words"][1]["start"]), (0.0, 0.9, 0.5))

    def test_silence_gives_no_segment(self):
        self.assertEqual(stt.into_segments([]), [])


class Run(unittest.TestCase):
    def test_the_model_and_the_packages_are_pinned(self):
        self.assertRegex(stt.REVISION, r"^[0-9a-f]{40}$")
        command = stt.command("in.wav", "out.json")
        self.assertIn("--exclude-newer", command)
        self.assertTrue(any(part.startswith("transformers") and "==" in part for part in command))

    def test_a_failure_carries_the_last_error_line(self):
        failed = subprocess.CompletedProcess([], 1, "", "loading\nout of memory\n")
        with mock.patch.object(subprocess, "run", return_value=failed), \
             self.assertRaisesRegex(stt.SpeechModelError, "out of memory"):
            stt.transcribe(Path("talk.m4a"))

    def test_it_returns_what_the_model_process_wrote(self):
        def fake(step, **_):
            if step[-1].endswith("segments.json"):
                Path(step[-1]).write_text(json.dumps([{"text": "hello"}]))
            return subprocess.CompletedProcess(step, 0, "", "")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(subprocess, "run", side_effect=fake):
            self.assertEqual(stt.transcribe(Path(tmp) / "talk.m4a"), [{"text": "hello"}])


if __name__ == "__main__":
    unittest.main()
