"""知識庫結構測試；標準函式庫即可執行。"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class PlanetKnowledgeTests(unittest.TestCase):
    def test_planets(self):
        data = json.loads((ROOT / "knowledge_base/planets.json").read_text(encoding="utf-8"))
        planets = data["planets"]
        expected = {"sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"}
        self.assertEqual(len(planets), 10)
        self.assertEqual({p["id"] for p in planets}, expected)
        for p in planets:
            with self.subTest(planet=p["id"]):
                self.assertEqual(set(p["domain_weights"]), {"work", "finance", "relationship", "social", "wellbeing"})
                for weight in p["domain_weights"].values():
                    self.assertIs(type(weight), int)
                    self.assertIn(weight, range(6))
                self.assertTrue(set(p["source_ids"]) <= set(data["sources"]))
                self.assertEqual(p["retrograde"]["applicable"], p["id"] not in {"sun", "moon"})
                self.assertEqual(p["retrograde"]["applicable"], p["retrograde"]["interpretation"] is not None)
                for key in ("theme", "natal", "transit", "support", "challenge", "action"):
                    self.assertTrue(p[key].strip())

if __name__ == "__main__":
    unittest.main()
