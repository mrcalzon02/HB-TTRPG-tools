import json
from pathlib import Path
import subprocess
import sys
import unittest

from tools.storyteller_guidance import get_guidance


ROOT = Path(__file__).resolve().parents[1]


class StorytellerGuidance(unittest.TestCase):
    def test_discovery_cached_core_and_byte_exact_cli(self):
        discovery = get_guidance([])
        revision = discovery["revision"]
        self.assertEqual(len(discovery["available_topics"]), 8)
        self.assertEqual([m["id"] for m in discovery["modules"]], ["core"])
        for topic in discovery["available_topics"]:
            packet = get_guidance([topic], known_revision=revision)
            resource = ROOT / "docs" / "storyteller-handbook" / "ai" / (topic + ".json")
            self.assertEqual(packet["modules"], [{"id": topic, "rules": json.loads(resource.read_bytes())["rules"]}])
        self.assertEqual([m["id"] for m in get_guidance(["detail"], known_revision="older")["modules"]], ["core", "detail"])
        expected = json.dumps(get_guidance(["detail"], known_revision=revision), ensure_ascii=False, separators=(",", ":")).encode()
        cmd = [sys.executable, str(ROOT / "tools/storyteller_guidance.py"), "detail", "--known-revision", revision, "--max-bytes"]
        self.assertEqual(subprocess.check_output(cmd + [str(len(expected))]), expected)
        too_small = subprocess.run(cmd + [str(len(expected)-1)], capture_output=True)
        self.assertEqual(too_small.returncode, 2)
        self.assertEqual(too_small.stdout, b"")
        self.assertIn(b"UTF-8 bytes", too_small.stderr)

    def test_reject_unknown_duplicate_and_ill_typed_requests(self):
        for ids in (["unregistered"], ["../core"], ["detail", "detail"], ["core", "detail", "rules", "context", "agency"], [False], "detail"):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                get_guidance(ids)
        for budget in (True, 0, 1251):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                get_guidance([], max_bytes=budget)


if __name__ == "__main__":
    unittest.main()
