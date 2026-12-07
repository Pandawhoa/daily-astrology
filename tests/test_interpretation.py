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

    def test_domain_ranking(self):
        events=[EVENT,{"transit_id":"venus","natal_id":"venus","aspect_id":"trine","strength":1,"natal_house":2,"transit_house":2}]
        c=prepare(events)
        for d,ids in c["domain_allowed"].items():
            rows={r["id"]:r for r in c["scores"]["contributions"]}
            self.assertEqual(ids,sorted(ids,key=lambda k:(-(rows[k]["support"][d]+rows[k]["challenge"][d]),k)))
        report=fallback(c)
        self.assertIn("venus.venus.trine",report["domains"]["finance"]["event_ids"])
        self.assertIn("mars.moon.square",report["caution"]["event_ids"])
        self.assertEqual(validate(report,c),report)

    def test_actual_contribution_includes_houses(self):
        a=prepare([dict(EVENT,natal_house=2,transit_house=2)])
        b=prepare([dict(EVENT,natal_house=10,transit_house=10)])
        self.assertGreater(a["scores"]["contributions"][0]["support"]["finance"],b["scores"]["contributions"][0]["support"]["finance"])

    def test_plain_language(self):
        r=generate([EVENT])
        paragraphs=[v["text"] for v in r["report"]["domains"].values()]
        self.assertEqual(len(set(paragraphs)),5)
        for p in paragraphs:
            self.assertIn("適合：",p)
            self.assertIn("留意：",p)
            self.assertNotIn("／",p)
        self.assertIn("感受",r["report"]["overall"]["text"])
