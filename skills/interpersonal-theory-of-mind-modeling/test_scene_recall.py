import copy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import scene_memory as memory
from scene_recall import actor_recall


HERE = Path(__file__).resolve().parent


class ActorRecallTests(unittest.TestCase):
    def setUp(self):
        self.scene = memory.read_json(HERE / "harbor-clerk-scene.json")
        self.start = self.scene["id"]
        self.ledger = memory.apply_scene(memory.blank(), self.scene)
        next_scene = copy.deepcopy(self.scene)
        next_scene.update(id="earlier.alphabetically", segment="Evening tide")
        next_scene["turns"][0]["text"] = "The ferry stayed here all morning."
        next_scene["turns"][0]["claims"][0]["proposition"] = "The ferry stayed here."
        next_scene["belief_updates"][0]["belief"] = "rejects"
        self.end = next_scene["id"]
        self.two = memory.apply_scene(self.ledger, next_scene)

    def test_clerk_receives_only_recognized_faces_heard_speech_and_own_belief(self):
        report = actor_recall(self.ledger, "clerk", as_of=self.start)
        self.assertEqual(report["observations"], [{"scene_id": self.start, "recognized": "captain"}])
        self.assertEqual(report["statements"][0]["utterance"], self.scene["turns"][0]["text"])
        self.assertEqual(report["beliefs"][0]["assessment"], "doubts")
        self.assertEqual(report["objective_truth"], "not-established")
        serialized = json.dumps(report)
        for private in ("mate", "Berth seven", "moved the cargo inland", "last tide", "heard_by"):
            self.assertNotIn(private, serialized)
        mate = actor_recall(self.ledger, "mate", as_of=self.start)
        self.assertIn("Berth seven", json.dumps(mate))
        self.assertNotIn("sealed ferry", json.dumps(mate))

    def test_explicit_cutoffs_survive_reordering_and_repeated_source_application(self):
        two = json.loads(json.dumps(self.two, sort_keys=True))
        self.assertEqual(memory.apply_scene(two, self.scene), two)
        order = [self.start, self.end]
        early = actor_recall(two, "clerk", before=self.end, scene_order=order)
        self.assertEqual([b["assessment"] for b in early["beliefs"]], ["doubts"])
        self.assertNotIn("all morning", json.dumps(early))
        first = actor_recall(two, "clerk", before=self.start, scene_order=order)
        self.assertEqual(first["counts"], dict(observations=0, statements=0, beliefs=0))
        later = actor_recall(two, "clerk", as_of=self.end, limit=1, scene_order=order)
        self.assertEqual(later["beliefs"][0]["assessment"], "rejects")
        self.assertEqual(len(later["statements"]), 1)
        self.assertEqual(later["counts"]["statements"], 2)

    def test_multi_scene_order_requires_a_reviewed_order_independent_of_object_keys(self):
        self.assertEqual(actor_recall(self.ledger, "clerk", as_of=self.start)["chronology_basis"],
                         "single-recorded-scene")
        old = copy.deepcopy(self.two)
        with self.assertRaisesRegex(ValueError, "reviewed scene_order"):
            actor_recall(old, "clerk", before=self.end)
        for order in (["unknown", self.start], [self.start], [self.start, self.start]):
            with self.assertRaises(ValueError):
                actor_recall(old, "clerk", before=self.end, scene_order=order)
        good = actor_recall(old, "clerk", before=self.end, scene_order=[self.start, self.end])
        self.assertEqual(good["chronology_basis"], "caller-supplied-application-order")
        self.assertEqual(good["counts"]["statements"], 1)

    def test_unauthorized_memories_claims_and_hidden_speaker_cannot_cross_to_clerk(self):
        led = copy.deepcopy(self.ledger)
        clerk = led["characters"]["clerk"]
        clerk["presence"] = []
        clerk["memories"].append(led["characters"]["mate"]["memories"][-1])
        forged = dict(clerk["beliefs"][0], claim_ref=self.start + "/t2/c2")
        clerk["beliefs"].append(forged)
        result = actor_recall(led, "clerk", as_of=self.start)
        self.assertIsNone(result["statements"][0]["speaker"])
        self.assertEqual(result["counts"]["beliefs"], 1)
        for private in ("captain", "cargo", "seven"):
            self.assertNotIn(private, json.dumps(result))

    def test_cli_honors_exclusive_and_rejects_ambiguous_cutoffs(self):
        with TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.json"
            ledger.write_text(json.dumps(self.ledger), encoding="utf-8")
            argv = [sys.executable, str(HERE / "scene_recall.py"), "--ledger", str(ledger), "--actor", "clerk"]
            done = subprocess.run([*argv, "--before", self.start], check=True, capture_output=True)
            self.assertEqual(json.loads(done.stdout)["counts"]["observations"], 0)
            bad = subprocess.run([*argv, "--as-of", self.start, "--before", self.end], capture_output=True)
            self.assertEqual(bad.returncode, 2)

    def test_recognition_never_confers_hearing_and_malformed_listeners_fail_closed(self):
        ledger = copy.deepcopy(self.ledger)
        ledger["characters"]["clerk"]["presence"][0]["recognized"].append("mate")
        report = actor_recall(ledger, "clerk", as_of=self.start)
        self.assertIn("mate", [r["recognized"] for r in report["observations"]])
        self.assertNotIn("Berth seven", json.dumps(report))
        ledger["scenes"][self.start]["turns"][1]["heard_by"] = "captain,clerk,mate"
        with self.assertRaises(ValueError):
            actor_recall(ledger, "clerk", as_of=self.start)


if __name__ == "__main__":
    unittest.main()
