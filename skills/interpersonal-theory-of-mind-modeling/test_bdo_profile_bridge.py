import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bdo_profile_bridge import ATTRACTION, IMPRESSION_COLUMNS, ROSTER, WEB, build, candidates, source_rows
from character_profile import review_character


class BDOBridge(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.write(ROSTER, ["Character ID", "Name"], [["A", "A"], ["B", "B"]])
        header = ["Web ID", "Observer Character ID", "Subject Character ID", "Chapter / Time", "Status"]
        header.extend(IMPRESSION_COLUMNS.values())
        self.write(WEB, header + ["Unknown-to-Observer Authorial Contradictions"], [
            ["WEB-1", "A", "B", "Rewrite Ch. 2", "Review"] + ["Reliable"] * len(IMPRESSION_COLUMNS) + ["HIDDEN"],
            ["WEB-2", "B", "A", "Rewrite Ch. 3", "Review"] + ["Unreliable"] * len(IMPRESSION_COLUMNS) + ["HIDDEN"],
        ])
        self.write(ATTRACTION, ["Attraction ID", "Character ID", "Entry Type", "Linked Person"], [
            ["ATTR-1", "A", "Person-specific imprint", "B"],
            ["ATTR-2", "B", "Preference", ""],
        ])
        self.scene = {
            "schema": "fiction.bdo-reviewed-scene.v1", "scene_id": "later", "observer": "A",
            "subject": "B", "personality_id": "WEB-1", "rewrite_chapter": 3, "observer_profile": {"adult": True},
            "subject_adult": True, "observations": [{"trait": "hair-color", "value": "blond", "source": "example:1"}],
            "preferences": [{"trait": "hair-color", "value": "blond", "kind": "attraction",
                             "domain": "romantic", "source": "example character notes"}],
        }

    def write(self, name, header, values):
        with (self.root / name).open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(values)

    def assemble(self):
        return build(*source_rows(self.root, "A", "B"), self.scene, "A", "B")

    def test_imports_exact_directions_and_not_author_secrets(self):
        packet = self.assemble()
        report = review_character(packet, "A", "B", "romantic")
        self.assertEqual(report["preference_checks"][0]["status"], "matches-observation")
        self.assertNotIn("HIDDEN", str(packet))
        self.assertNotIn("Unreliable", str(packet))
        self.assertIn("WEB-1", str(report))

    def test_no_automatic_latest_or_reverse(self):
        result = candidates(*source_rows(self.root, "A", "B"))
        self.assertEqual([row["id"] for row in result["personality_rows"]], ["WEB-1"])
        self.scene["personality_id"] = "WEB-2"
        with self.assertRaisesRegex(ValueError, "not for this viewpoint"):
            self.assemble()

    def test_no_single_person_imprint_as_general_type(self):
        self.scene["preferences"][0]["record_id"] = "ATTR-1"
        with self.assertRaisesRegex(ValueError, "person-specific imprint"):
            self.assemble()

    def test_accepts_source_for_preference_without_existing_row(self):
        packet = self.assemble()
        self.assertEqual(packet["profiles"]["A"]["preferences"][0]["source"], "example character notes")

    def test_later_row_is_rejected_even_for_the_correct_pair(self):
        self.scene["rewrite_chapter"] = 1
        with self.assertRaisesRegex(ValueError, "later rewrite chapter 2"):
            self.assemble()

    def test_same_chapter_requires_explicit_event_provenance(self):
        self.scene["rewrite_chapter"] = 2
        with self.assertRaisesRegex(ValueError, "exact same-chapter source"):
            self.assemble()
        self.scene["same_chapter_source"] = "Rewrite Ch. 2"
        self.assertTrue(self.assemble()["viewpoints"]["A"]["B"]["impressions"])

    def test_no_chapter_or_legacy_label_is_not_guessed(self):
        del self.scene["rewrite_chapter"]
        with self.assertRaisesRegex(ValueError, "reviewed scene"):
            self.assemble()
        web, attraction = source_rows(self.root, "A", "B")
        web["WEB-1"]["Chapter / Time"] = "Original draft Ch. 2"
        self.scene["rewrite_chapter"] = 2
        with self.assertRaisesRegex(ValueError, "recognized rewrite chapter"):
            build(web, attraction, self.scene, "A", "B")

    def test_duplicate_roster_id_rejected(self):
        self.write(ROSTER, ["Character ID", "Name"], [["A", "A"], ["A", "B"]])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.assemble()


if __name__ == "__main__":
    unittest.main()
