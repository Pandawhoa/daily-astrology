import unittest
from datetime import date,datetime
from src.natal_chart import utc_local,day_bounds,house
from src.transit import strength
from src.daily import daily_report

class FakeEngine:
    name="synthetic-test-only"
    def longitude(self,body,instant):
        return 0
    def angles(self,instant,latitude,longitude):
        return {"asc":0,"mc":270}

class CoreTests(unittest.TestCase):
    def test_wrap(self):
        self.assertAlmostEqual(strength(359,1,0,3),1/3)
        self.assertEqual(strength(315,195,120,3),1)
        self.assertEqual(strength(3,0,0,3),0)
    def test_house(self):
        self.assertEqual(house(90,180),10)
    def test_dst(self):
        start,end=day_bounds(date(2025,3,9),"America/New_York")
        self.assertEqual((end-start).total_seconds(),23*3600)
        with self.assertRaises(ValueError):
            utc_local(datetime(2025,3,9,2,30),"America/New_York")
        with self.assertRaises(ValueError):
            utc_local(datetime(2025,11,2,1,30),"America/New_York")
    def test_pipeline(self):
        r=daily_report(FakeEngine(),datetime(2000,1,1,12),"Asia/Taipei",25,121,date(2026,12,7),"Asia/Taipei")
        self.assertEqual(r["mode"],"template")
        self.assertTrue(r["evidence"])
        self.assertEqual(r["ephemeris"],"synthetic-test-only")

    def test_unknown_birth_pipeline(self):
        r=daily_report(FakeEngine(),date(2000,1,1),"Asia/Taipei",None,None,date(2026,12,7),"Asia/Taipei")
        self.assertFalse(r["scores"]["birth_time_known"])
        self.assertTrue(r["astronomical_events"])
        for e in r["astronomical_events"]:
            self.assertNotIn(e["natal_id"],("asc","mc"))
            self.assertIsNone(e["natal_house"])
            self.assertIsNone(e["transit_house"])
            self.assertLess(e["strength"],1)

    def test_unstable_natal_moon(self):
        from src.transit import daily_events
        from src.ephemeris import BODIES
        chart={"points":{},"houses":{},"birth_time_known":False,
               "birth_samples":{b:([0,12] if b=="moon" else [0]) for b in BODIES}}
        events=daily_events(FakeEngine(),chart,date(2026,12,7),"Asia/Taipei")
        self.assertFalse(any(e["natal_id"]=="moon" for e in events))
        self.assertTrue(any(e["natal_id"]=="sun" for e in events))

    def test_exact_crossing_wrap_and_motion(self):
        from datetime import timedelta, timezone
        from src.transit import exact_crossings, motion
        start=datetime(2026,1,1,tzinfo=timezone.utc)
        class Moving:
            def longitude(self,body,t):
                return (359+(t-start).total_seconds()/600)%360
        hits=exact_crossings(Moving(),"moon",0,0,start,start+timedelta(hours=1))
        self.assertEqual(len(hits),1)
        self.assertLess(abs((hits[0]-start).total_seconds()-600),1)
        self.assertEqual(motion(Moving(),"moon",hits[0])[1],"direct")

    def test_retrograde_and_stationary(self):
        from datetime import timezone
        from src.transit import motion
        start=datetime(2026,1,1,tzinfo=timezone.utc)
        class Reverse:
            def longitude(self,body,t):
                return (- (t-start).total_seconds()/3600)%360
        self.assertEqual(motion(Reverse(),"mercury",start)[1],"retrograde")
        self.assertEqual(motion(FakeEngine(),"mercury",start)[1],"stationary")
