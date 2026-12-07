import unittest
from datetime import datetime, date, timezone
from src.ephemeris import AstronomyEngine, BODIES, signed_delta
from src.daily import daily_report

class AstronomyIntegrationTests(unittest.TestCase):
    def test_real_pipeline(self):
        engine=AstronomyEngine()
        instant=datetime(2000,1,1,12,tzinfo=timezone.utc)
        for body in BODIES:
            self.assertTrue(0 <= engine.longitude(body,instant) < 360)
        angles=engine.angles(instant,25,121)
        self.assertTrue(all(0 <= x < 360 for x in angles.values()))
        result=daily_report(engine,datetime(2000,1,1,12),"Asia/Taipei",25,121,date(2026,12,7),"Asia/Taipei")
        self.assertEqual(result["mode"],"template")
        self.assertTrue(result["evidence"])
        self.assertEqual(result["date"],"2026-12-07")
        self.assertTrue(all(0<=v<=100 for v in result["scores"]["overall"].values()))
