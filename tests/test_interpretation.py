import unittest
import json
from src.interpretation import generate,prepare,fallback,validate

EVENT={"transit_id":"mars","natal_id":"moon","aspect_id":"square","strength":1}

class InterpretationTests(unittest.TestCase):
    def test_template(self):
        r=generate([EVENT])
        self.assertEqual(r["mode"],"template")
        self.assertEqual(r["report"]["overall"]["event_ids"],["mars.moon.square"])
        self.assertEqual(len(r["report"]["domains"]),5)
    def test_empty(self):
        r=generate([],provider=lambda *_: self.fail("provider should not be called"))
        self.assertEqual(r["scores"]["status"],"no_events")
        self.assertEqual(r["report"]["overall"]["event_ids"],[])
    def test_valid_provider(self):
        c=prepare([EVENT])
        r=generate([EVENT],provider=lambda *_:json.dumps(fallback(c)))
        self.assertEqual(r["mode"],"ai_unreviewed")
    def test_fabricated_id(self):
        c=prepare([EVENT])
        p=fallback(c)
        p["overall"]["event_ids"]=["sun.sun.trine"]
        with self.assertRaises(ValueError):
            validate(p,c)
        self.assertEqual(generate([EVENT],provider=lambda *_:json.dumps(p))["mode"],"template_fallback")
    def test_bad_json(self):
        self.assertEqual(generate([EVENT],provider=lambda *_:"bad json")["mode"],"template_fallback")
    def test_no_birth_time(self):
        r=generate([dict(EVENT,natal_id="asc")],birth_time_known=False)
        self.assertFalse(r["evidence"])
        self.assertTrue(r["limitations"])
    def test_scores_not_overwritten(self):
        p=fallback(prepare([EVENT]))
        p["scores"]={"overall":100}
        self.assertEqual(generate([EVENT],provider=lambda *_:json.dumps(p))["mode"],"template_fallback")
