import unittest

from verify_prose_quotes import labelled_title, norm, quoted_spans

TITLES = [norm("teaching cars to think").split(),
          norm("ai music generation from prompt to production").split()]


class TestQuotedSpans(unittest.TestCase):
    def test_short_quote_does_not_shift_the_pairing(self):
        # The old {20,300} regex skipped "root node" and paired its closing
        # mark with the next opening mark, checking the author's own words.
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


class TestLabelledTitle(unittest.TestCase):
    def _check(self, text):
        q, _, offset = quoted_spans(text, 4)[0]
        return labelled_title(text, offset, q, TITLES)

    def test_labelled_real_title_is_a_title(self):
        self.assertTrue(self._check('The talk\'s own title, "Teaching Cars to Think," names it.'))

    def test_unlabelled_real_title_is_still_checked(self):
        # A title printed as speech is check_title_quotes.py's defect to report.
        self.assertFalse(self._check('As Hwang put it, "Teaching Cars to Think," and so on.'))

    def test_label_without_a_real_title_is_still_checked(self):
        # The word "title" must not excuse invented text.
        self.assertFalse(self._check('The talk\'s title, "Models That Dream of Sheep," says it.'))


if __name__ == "__main__":
    unittest.main()
