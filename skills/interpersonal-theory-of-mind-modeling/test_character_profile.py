"""Check the pre-scene view without editing story state or revealing canon."""
import copy
import json
from pathlib import Path
import unittest

from character_profile import review_character


class ProfileReview(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path(__file__).with_name("character-profile-example.json").read_text())

    def review(self, context="romantic"):
        return review_character(self.case, "clerk", "guest", context)

    def test_perception_drives_match_and_no_hidden_facts(self):
        old = copy.deepcopy(self.case)
        report = self.review()
        cue = report["preference_checks"][0]
        self.assertEqual(cue["status"], "matches-observation")
        self.assertIn("apparent wig", cue["observation_sources"][0])
        self.assertNotIn("auburn", json.dumps(report))
        self.assertNotIn("old map", json.dumps(report))
        self.assertEqual(report["scene_outcome"], "not-inferred")
        self.assertEqual(report["consent"], "not-assessed")
        self.assertEqual(report["reciprocity"], "not-assessed")
        self.assertIn("professional on duty", report["observer_profile"]["boundaries"][0]["text"])
        self.assertEqual(self.case, old)

    def test_general_dislike_and_domain_specific_trust(self):
        self.case["viewpoints"]["clerk"]["guest"]["impressions"].append(
            {"domain": "affection", "text": "Fond of the guest", "source": "chapter.2"})
        report = self.review("general")
        self.assertEqual([row["kind"] for row in report["preference_checks"]], ["dislike"])
        self.assertEqual([row["domain"] for row in report["impressions"]], ["trust", "affection"])

    def test_reverse_is_not_reciprocal_and_absent_does_not_match(self):
        reverse = review_character(self.case, "guest", "clerk", "romantic")
        self.assertFalse(reverse["encounter_recorded"])
        self.assertFalse(reverse["romance_assessed"])
        self.assertEqual(reverse["impressions"], [])
        self.assertEqual(reverse["preference_checks"], [])

    def test_unknown_remains_unknown_despite_canon(self):
        obs = self.case["viewpoints"]["clerk"]["guest"]["observations"]
        obs.pop(0)
        self.assertEqual(self.review()["preference_checks"][0]["status"], "unknown")

    def test_contradiction_is_not_resolved_by_canon(self):
        self.case["viewpoints"]["clerk"]["guest"]["observations"].append(
            {"trait": "hair-color", "value": "black", "source": "harbor.reception:6"})
        self.assertEqual(self.review()["preference_checks"][0]["status"], "conflicting-observations")

    def test_no_romance_without_explicit_adult_canon(self):
        for adult in (None, False, 1):
            self.case["profiles"]["guest"]["adult"] = adult
            report = self.review()
            self.assertFalse(report["romance_assessed"])
            self.assertEqual(report["preference_checks"], [])

    def test_no_match_is_not_dislike(self):
        self.case["viewpoints"]["clerk"]["guest"]["observations"][0]["value"] = "silver"
        cue = self.review()["preference_checks"][0]
        self.assertEqual(cue["status"], "does-not-match")
        self.assertEqual(cue["kind"], "attraction")


if __name__ == "__main__":
    unittest.main()
