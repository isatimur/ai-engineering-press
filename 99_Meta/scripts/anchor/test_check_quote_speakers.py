import unittest

from check_quote_speakers import attribution_holds, credited_names, presenter_text

TANG = "fuzzing in the genai era leonard tang haize labs"
SOMAL = "scaling ai agents without breaking reliability preeti somal temporal"


class TestCreditedNames(unittest.TestCase):
    def test_name_before_attribution_verb(self):
        self.assertIn("Preeti Somal", credited_names("Preeti Somal says ", ""))

    def test_possessive_form(self):
        self.assertIn("Jack Morris", credited_names("Jack Morris's phrase puts ", ""))

    def test_trailing_says_name(self):
        self.assertIn("Quan Vuong", credited_names("", ", says Quan Vuong."))

    def test_parenthetical_attribution(self):
        self.assertIn("Alex Atallah", credited_names("", " (Alex Atallah, OpenRouter)"))

    def test_surname_with_a_capital_inside(self):
        self.assertEqual(credited_names("", " (Justin McCarthy, Diffusion)"), ["Justin McCarthy"])
        self.assertEqual(credited_names("McCarthy says ", ""), ["McCarthy"])

    def test_sentence_openers_are_not_names(self):
        self.assertEqual(credited_names("This says ", ""), [])


class TestAttributionHolds(unittest.TestCase):
    def test_second_hand_quote_passes_when_the_relayer_gave_the_talk(self):
        for tail in (" (Dax Raad, quoted by Leonard Tang, Haize Labs)",
                     " (Geoffrey Huntley, cited by Leonard B. Tang)"):
            self.assertTrue(attribution_holds("", tail, [TANG]), tail)

    def test_second_hand_quote_with_the_wrong_relayer_is_flagged(self):
        tail = " (Dax Raad, quoted by Preeti Somal, Temporal)"
        self.assertFalse(attribution_holds("", tail, [TANG]))

    def test_correct_speaker_passes(self):
        self.assertTrue(attribution_holds("Leonard Tang says ", "", [TANG]))

    def test_wrong_speaker_is_flagged(self):
        self.assertFalse(attribution_holds("Preeti Somal says ", "", [TANG]))

    def test_second_speaker_in_same_sentence_passes(self):
        lead = ("Aakanksha Chowdhery describes majority voting, "
                "and Leonard Tang at Haize Labs has ")
        self.assertTrue(attribution_holds(lead, "", [TANG]))

    def test_unrelated_nearby_name_does_not_rescue_a_real_error(self):
        lead = "Preeti Somal says "
        self.assertFalse(attribution_holds(lead, "", [TANG]))
        self.assertTrue(attribution_holds(lead, "", [SOMAL]))


class TestPresenterText(unittest.TestCase):
    NOTE = ("# Mission-Critical Evals at Scale\n\n## Summary\n"
            "Christopher Lovejoy (a medical doctor turned AI engineer at Anterior) describes "
            "eval infrastructure for prior-authorization decisions serving insurers that cover "
            "fifty million lives, and much later cites Jane Roe on review staffing.\n")

    def test_summary_opening_names_a_presenter_the_slug_lacks(self):
        slug = "mission critical evals at scale " + presenter_text(self.NOTE).lower()
        self.assertTrue(attribution_holds("Christopher Lovejoy describes ", "", [slug]))

    def test_a_name_past_the_opening_does_not_count(self):
        slug = presenter_text(self.NOTE).lower()
        self.assertFalse(attribution_holds("Jane Roe says ", "", [slug]))

    def test_note_without_summary_adds_nothing(self):
        self.assertEqual(presenter_text("# Title\n\nbody\n"), "")


if __name__ == "__main__":
    unittest.main()
