import unittest
from src.scoring import score

def event(t="jupiter", n="sun", a="trine", s=1, **kwargs):
    return dict(transit_id=t,natal_id=n,aspect_id=a,strength=s,**kwargs)

class ScoringTests(unittest.TestCase):
    def test_empty(self):
        r=score([])
        self.assertEqual(r["status"],"no_events")
        self.assertEqual(r["overall"],{"support":0.0,"challenge":0.0})
    def test_channels(self):
        r=score([event(),event("mars","moon","square")])
        self.assertGreater(r["overall"]["support"],0)
        self.assertGreater(r["overall"]["challenge"],0)
    def test_dedup_and_order(self):
        a,b=event(),event("mars","moon","square")
        self.assertEqual(score([a,b]),score([b,a,a,event(s=.2)]))
    def test_unknown_birth(self):
        a=event(natal_house=10,transit_house=2)
        b=event(n="asc")
        self.assertEqual(score([a,b],birth_time_known=False),score([event()],birth_time_known=False))
    def test_invalid(self):
        for s in (-1,2,float("nan"),True):
            with self.assertRaises(ValueError):
                score([event(s=s)])
    def test_layer_cap(self):
        r=score([event(n=n) for n in ("sun","moon","venus","mars","mercury")])
        self.assertEqual(len(r["selected_event_ids"]),3)
        self.assertEqual(r["eligible_count"],5)
    def test_bounds(self):
        r=score([event(t,n,a) for t in ("jupiter","mars","moon") for n in ("sun","moon","venus") for a in ("square","trine")])
        for v in r["domains"].values():
            self.assertTrue(all(0<=x<=100 for x in v.values()))
