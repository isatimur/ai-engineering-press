import unittest

from verify_prose_quotes import labelled_title, norm, quoted_spans, subseq_match

TITLES = [norm("teaching cars to think").split(),
          norm("ai music generation from prompt to production").split()]


class TestQuotedSpans(unittest.TestCase):
    def test_short_quote_does_not_shift_the_pairing(self):
        text = ('the "root node" problem, the place to start, in what they call '
                'the "era of experience and of agents that learn."')
        quotes = [q for q, _, _ in quoted_spans(text, 4)]
        self.assertEqual(quotes, ["era of experience and of agents that learn."])

    def test_span_never_crosses_a_paragraph(self):
        text = 'an "unclosed quote that runs on\n\ninto the next paragraph" here'
        self.assertEqual(quoted_spans(text, 4), [])

    def test_line_number_is_one_based(self):
        text = 'first line\nhe said "this is a long enough quote to check"'
        self.assertEqual(quoted_spans(text, 4)[0][1], 2)


class TestSubseqMatch(unittest.TestCase):
    def _match(self, quote, tape):
        return subseq_match(norm(quote).split(), norm(tape).split())

    def test_a_dropped_filler_still_matches(self):
        self.assertTrue(self._match("agents are the bottleneck", "agents are, um, the bottleneck"))

    def test_a_dropped_negation_does_not_match(self):
        for tape in ("agents are not the bottleneck", "agents are never the bottleneck",
                     "agents, they aren't, are the bottleneck"):
            self.assertFalse(self._match("agents are the bottleneck", tape), tape)

    def test_a_quoted_negation_matches(self):
        self.assertTrue(self._match("agents are not the bottleneck",
                                    "agents are not really the bottleneck"))

    def test_a_later_clean_occurrence_matches(self):
        self.assertTrue(self._match("agents are the bottleneck",
                                    "agents are not the bottleneck but agents are the bottleneck"))


class TestLabelledTitle(unittest.TestCase):
    def _check(self, text):
        q, _, offset = quoted_spans(text, 4)[0]
        return labelled_title(text, offset, q, TITLES)

    def test_labelled_real_title_is_a_title(self):
        self.assertTrue(self._check('The talk\'s own title, "Teaching Cars to Think," names it.'))

    def test_unlabelled_real_title_is_still_checked(self):
        self.assertFalse(self._check('As Hwang put it, "Teaching Cars to Think," and so on.'))

    def test_label_without_a_real_title_is_still_checked(self):
        self.assertFalse(self._check('The talk\'s title, "Models That Dream of Sheep," says it.'))


if __name__ == "__main__":
    unittest.main()
