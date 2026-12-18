"""Can the evidence tools read a Whisper transcript, and does a bad one stay out?

The anchor parser (anchor/vtt.py) takes words only from cue lines with inline
timestamps. A Whisper VTT written as plain cue text would load as zero words,
and every Source Anchor on that talk would fail. These cases feed fake Whisper
segments through the real writer and the real parser. No network, no MLX.

Run:  cd 99_Meta/scripts && python3 test_ingest_whisper_fallback.py
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "anchor"))
import ingest_ai_engineer_videos as ing  # noqa: E402
from vtt import load_word_stream  # noqa: E402


def seg(start, text, words_per_second=3.0):
    words = text.split()
    return {"start": start, "end": start + len(words) / words_per_second, "text": text,
            "words": [{"word": " " + w, "start": start + i / words_per_second,
                       "end": start + (i + 1) / words_per_second} for i, w in enumerate(words)]}


def talk(n_segments=60):
    return [seg(i * 5.0, f"this is sentence number {i} about Khan Academy and agents")
            for i in range(n_segments)]


class WhisperVtt(unittest.TestCase):
    def write(self, segments):
        p = Path(tempfile.mkdtemp()) / "vid.en.vtt"
        p.write_text(ing.whisper_vtt(segments, "test-model"), encoding="utf-8")
        return p

    def test_anchor_parser_reads_every_word_with_its_time(self):
        p = self.write([seg(61.5, "we transformed Khan Academy into an AI-first organization")])
        stream = load_word_stream(str(p))
        self.assertEqual([w.word for w in stream],
                         ["we", "transformed", "Khan", "Academy", "into", "an",
                          "AI-first", "organization"])
        self.assertEqual(stream[0].timestamp, "00:01:01.500")
        self.assertEqual(stream[2].timestamp, "00:01:02.167")

    def test_plain_text_keeps_the_words_and_drops_the_provenance_note(self):
        p = self.write([seg(0, "hello from the stage")])
        text = ing.vtt_to_text(p.read_text())
        self.assertIn("hello from the stage", text)
        self.assertNotIn("transcript_source", text)

    def test_provenance_is_marked_in_the_file(self):
        p = self.write([seg(0, "hello")])
        self.assertIn(ing.WHISPER_MARK, p.read_text()[:400])

    def test_timestamps_past_an_hour(self):
        self.assertEqual(ing._vtt_ts(3723.25), "01:02:03.250")


class LooksLikeATalk(unittest.TestCase):
    def test_a_normal_talk_passes(self):
        self.assertTrue(ing.looks_like_a_talk(talk()))

    def test_too_few_words_fails(self):
        self.assertFalse(ing.looks_like_a_talk(talk(3)))

    def test_a_repetition_loop_fails(self):
        loop = talk(40) + [seg(300 + i, "thank you for watching") for i in range(10)]
        self.assertFalse(ing.looks_like_a_talk(loop))


class FallbackIsOptIn(unittest.TestCase):
    def test_without_the_flag_a_429_still_writes_no_note(self):
        video = ing.Video(id="abcdefghijk", title="t", url="https://example.invalid/v",
                          description="", duration_string="", duration_seconds=None,
                          playlist_index=1, view_count=None)
        blocked = mock.Mock(returncode=1, stderr="ERROR: HTTP Error 429: Too Many Requests")
        env = {k: v for k, v in os.environ.items() if k != "INGEST_AUDIO_FALLBACK"}
        with mock.patch.dict(os.environ, env, clear=True), \
             mock.patch.object(ing, "run", return_value=blocked), \
             mock.patch.object(ing, "TRANSCRIPT_DIR", Path(tempfile.mkdtemp())), \
             mock.patch.object(ing.time, "sleep"), \
             mock.patch.object(ing, "transcribe_audio") as audio:
            (ing.TRANSCRIPT_DIR / "raw").mkdir()
            with self.assertRaises(ing.TranscriptFetchBlocked):
                ing.fetch_transcript(video)
            audio.assert_not_called()


if __name__ == "__main__":
    unittest.main()
