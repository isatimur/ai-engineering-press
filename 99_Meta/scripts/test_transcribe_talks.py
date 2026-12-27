import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "anchor"))
import ingest_ai_engineer_videos as ing  # noqa: E402
import speech_to_text  # noqa: E402
import transcribe_talks as line  # noqa: E402

QUOTED, NEW, OLD = "quotedtalk1", "newesttalk1", "oldesttalk1"


def segments(count=60, word="agents"):
    out = []
    for i in range(count):
        words = f"this is sentence number {i} about {word} and tests".split()
        out.append({"start": i * 5.0, "end": i * 5.0 + 4, "text": " ".join(words),
                    "words": [{"word": f" {w}", "start": i * 5.0 + n * 0.4} for n, w in enumerate(words)]})
    return out


class Line(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "01_Videos").mkdir()
        (self.root / "claims").mkdir()
        self.transcripts = self.root / "transcripts"
        (self.transcripts / "raw").mkdir(parents=True)
        for index, video_id in ((5, QUOTED), (9, NEW), (1, OLD)):
            (self.root / "01_Videos" / f"{index:03d}-{video_id}-a-talk.md").write_text("duration_seconds: 300\n")
        (self.root / "claims" / "Claims Ledger.md").write_text(
            f"- **Anchor:** `{QUOTED}` 00:00:01.000 → 00:00:02.000 · confidence: high\n")
        self.store = line.Store(self.transcripts)
        self.talks = line.list_talks(self.root)

    def captions(self, video_id, segs, mark=False):
        text = ing.speech_vtt(segs)
        (self.transcripts / "raw" / f"{video_id}.en.vtt").write_text(
            text if mark else text.replace(ing.SPEECH_MODEL_MARK, "NOTE captions"))

    def run_line(self, queue, heard=None, stderr=None):
        def fetch(url, folder):
            if stderr:
                return subprocess.CompletedProcess([], 1, "", stderr), None
            audio = folder / "audio.m4a"
            audio.write_bytes(b"sound")
            return subprocess.CompletedProcess([], 0, "", ""), audio
        with mock.patch.object(ing, "download_audio", side_effect=fetch) as download, \
             mock.patch.object(speech_to_text, "transcribe", return_value=heard), \
             contextlib.redirect_stdout(io.StringIO()):
            code = line.run_queue(queue, self.store, pause=0)
        return code, download.call_count

    def ids(self, everything=False):
        return [t.id for t in line.waiting(self.talks, self.store, everything)]

    def test_quoted_talks_go_first_then_the_newest(self):
        self.assertEqual(self.ids(), [QUOTED])
        self.assertEqual(self.ids(everything=True), [QUOTED, NEW, OLD])

    def test_a_good_transcript_is_stored_and_leaves_the_queue(self):
        self.captions(QUOTED, segments())
        self.assertEqual(self.run_line(self.talks[:1], segments())[0], 0)
        self.assertIn(ing.SPEECH_MODEL_MARK, self.store.path(QUOTED).read_text())
        self.assertEqual(self.ids(), [])

    def test_captions_that_this_model_made_are_not_made_again(self):
        self.captions(QUOTED, segments(), mark=True)
        self.assertEqual(self.ids(), [])

    def test_a_transcript_that_stops_early_is_rejected(self):
        code, _ = self.run_line(self.talks[:1], segments(45))
        self.assertEqual(code, line.EXIT_FAILED)
        self.assertFalse(self.store.path(QUOTED).exists())
        self.assertIn("stops at", self.store.parked()[QUOTED]["why"])

    def test_the_audio_of_another_talk_is_rejected(self):
        other = [dict(s, words=[dict(w, word=f" other{n}") for n, w in enumerate(s["words"])]) for s in segments()]
        self.captions(QUOTED, other)
        self.run_line(self.talks[:1], segments())
        self.assertFalse(self.store.path(QUOTED).exists())
        self.assertIn("agree with the captions", self.store.parked()[QUOTED]["why"])

    def test_a_talk_is_parked_after_three_failures(self):
        for _ in range(line.MAX_ATTEMPTS):
            self.assertEqual(self.ids(), [QUOTED])
            self.run_line(self.talks[:1], segments(3))
        self.assertEqual(self.ids(), [])

    def test_success_clears_earlier_failures(self):
        self.run_line(self.talks[:1], segments(3))
        self.run_line(self.talks[:1], segments())
        self.assertEqual(self.store.parked(), {})

    def test_a_rate_limit_stops_the_line_and_blames_no_talk(self):
        code, downloads = self.run_line(self.talks, stderr="ERROR: HTTP Error 429: Too Many Requests")
        self.assertEqual((code, downloads), (line.EXIT_RATE_LIMITED, 1))
        self.assertEqual(self.store.parked(), {})

    def test_one_broken_talk_does_not_stop_the_line(self):
        code, downloads = self.run_line(self.talks, stderr="ERROR: Video unavailable")
        self.assertEqual((code, downloads), (line.EXIT_FAILED, 3))
        self.assertEqual(len(self.store.parked()), 3)


if __name__ == "__main__":
    unittest.main()
