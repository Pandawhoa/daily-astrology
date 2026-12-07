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
