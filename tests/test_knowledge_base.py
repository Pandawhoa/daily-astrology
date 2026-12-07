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


class FoundationKnowledgeTests(unittest.TestCase):
    def load(self, name):
        return json.loads((ROOT / "knowledge_base" / (name + ".json")).read_text(encoding="utf-8"))

    def test_houses(self):
        rows = self.load("houses")["houses"]
        self.assertEqual([h["id"] for h in rows], list(range(1, 13)))
        for h in rows:
            self.assertEqual(set(h["domain_weights"]), {"work", "finance", "relationship", "social", "wellbeing"})
            for w in h["domain_weights"].values():
                self.assertIs(type(w), int)
                self.assertIn(w, range(6))

    def test_signs(self):
        ids = {p["id"] for p in self.load("planets")["planets"]}
        rows = self.load("signs")["signs"]
        self.assertEqual(len(rows), 12)
        self.assertEqual(len({s["id"] for s in rows}), 12)
        for i, s in enumerate(rows):
            self.assertEqual((s["index"], s["start_degree"], s["end_degree_exclusive"]), (i, 30*i, 30*(i+1)))
            self.assertIn(s["traditional_ruler"], ids)
            self.assertIn(s["modern_ruler"], ids)

    def test_aspects(self):
        rows = self.load("aspects")["aspects"]
        self.assertEqual([(a["angle"], a["orb"]) for a in rows], [(0,3),(60,2),(90,3),(120,3),(180,3)])

if __name__ == "__main__":
    unittest.main()
