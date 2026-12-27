import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_quotes import compare, compare_ledgers, report  # noqa: E402
from vtt import TimedWord, normalize  # noqa: E402

SPOKEN = "so the best score we saw was 16% and we did not expect that from a code base this small"


def stream(text, first=60):
    return [TimedWord(w, normalize(w), f"00:{(first + i // 3) // 60:02d}:{(first + i // 3) % 60:02d}.000")
            for i, w in enumerate(text.split()) if normalize(w)]


def compared(quote, heard=SPOKEN, start="00:01:00.000"):
    return compare(quote, start, stream(heard))


class SameWords(unittest.TestCase):
    def assertSame(self, quote, heard=SPOKEN):
        self.assertEqual(compared(quote, heard), (True, []))

    def test_identical(self):
        self.assertSame("the best score we saw was 16%")

    def test_spelling_that_sounds_the_same(self):
        self.assertSame("The best score we saw was 16 percent")
        self.assertSame("a codebase this small")
        self.assertSame("it took five-minute talks", "it took 5 minute talks")

    def test_fillers_and_repeated_words(self):
        self.assertSame("we uh we did not expect that")


class PlantedErrors(unittest.TestCase):
    def only_difference(self, quote):
        found, differs = compared(quote)
        self.assertTrue(found)
        self.assertEqual(len(differs), 1)
        return differs[0]

    def test_a_changed_number_is_serious(self):
        d = self.only_difference("the best score we saw was 60%")
        self.assertEqual((d.book, d.heard, d.changes_meaning), ("60", "16", True))

    def test_a_lost_negation_is_serious(self):
        d = self.only_difference("and we did expect that from")
        self.assertEqual((d.book, d.heard, d.changes_meaning), ("", "not", True))

    def test_a_changed_word_is_reported(self):
        d = self.only_difference("the best store we saw was 16%")
        self.assertEqual((d.book, d.heard, d.changes_meaning), ("store", "score", False))

    def test_every_single_word_swap_is_caught(self):
        words = "the best score we saw was 16% and we did not expect that".split()
        for i in range(len(words)):
            with self.subTest(word=words[i]):
                self.assertTrue(compared(" ".join([*words[:i], "zebra", *words[i + 1:]]))[1])

    def test_a_quote_from_elsewhere_is_not_found(self):
        self.assertFalse(compared("completely different words about gardening tools")[0])

    def test_a_quote_far_from_its_anchor_is_not_found(self):
        self.assertFalse(compared("the best score we saw was 16%", start="00:09:00.000")[0])


class Report(unittest.TestCase):
    def test_counts_and_talks_without_a_local_transcript(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "claims" / "Claims Ledger.md"
            ledger.parent.mkdir()
            ledger.write_text("".join(
                f"- **Anchor:** `{video}` 00:00:01.000 → 00:00:02.000 · confidence: high\n- **Quote:** \"{quote}\"\n"
                for video, quote in (("aaaaaaaaaaa", "we ship 16 times"), ("aaaaaaaaaaa", "we ship 60 times"),
                                     ("bbbbbbbbbbb", "nobody heard this"))))
            (Path(tmp) / "aaaaaaaaaaa.vtt").write_text(
                "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\n<00:00:01.000><c> we</c><00:00:01.500><c> ship</c>"
                "<00:00:02.000><c> 16</c><00:00:02.500><c> times</c>\n")
            text = report(*compare_ledgers([ledger], Path(tmp)))
        self.assertIn("2 quotes compared, 1 identical, 1 differ, 0 not heard, 1 have no local transcript", text)
        self.assertIn("book has **60**, the audio has **16**", text)


if __name__ == "__main__":
    unittest.main()
