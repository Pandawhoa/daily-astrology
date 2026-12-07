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

    def test_independent_reference(self):
        # Synthetic dates and locations; reference values computed separately
        # with Swiss Ephemeris 2.10.03, FLG_MOSEPH, tropical geocentric, houses W.
        # Numeric fixtures only; no Swiss Ephemeris dependency in this project.
        fixtures = [["2000-01-01T12:00:00+00:00",25,121,[280.36891967534336,223.32377543840957,271.8892750074874,241.5657983261687,327.9633133185202,25.25303030942177,40.39563895600193,314.8092231658263,303.19298122364415,251.45470884674097],136.6139158476394,43.9151366130609],["2026-12-07T00:00:00+00:00",0,0,[254.8783182293075,232.33685874424424,240.9736045535574,211.76456902466293,154.05053282615364,146.96489304762653,7.945536289400835,63.21494310014806,1.6229155035050438,303.68853013132343],164.5634028547396,76.91413762237927],["1985-06-15T08:00:00+00:00",40,-74,[84.16149126613156,48.648024638509625,93.49008110275113,38.43840861479539,93.91968439896088,316.7913320009554,232.71748540746114,255.63987731703762,272.46760428024044,212.1236135917691],59.59691462885961,307.1477075391254]]
        engine=AstronomyEngine()
        for stamp,lat,lon,points,asc,mc in fixtures:
            instant=datetime.fromisoformat(stamp)
            for body,expected in zip(BODIES,points):
                error=abs(signed_delta(engine.longitude(body,instant),expected))
                print(f"{stamp} {body}: error={error:.6f} deg")
                self.assertLess(error,0.1,(stamp,body))
            angles=engine.angles(instant,lat,lon)
            for name,expected in (("asc",asc),("mc",mc)):
                error=abs(signed_delta(angles[name],expected))
                print(f"{stamp} {name}: error={error:.6f} deg")
                self.assertLess(error,0.1,(stamp,name))

    def test_real_unknown_birth(self):
        r=daily_report(AstronomyEngine(),date(2000,1,1),"Asia/Taipei",None,None,date(2026,12,7),"Asia/Taipei")
        self.assertFalse(r["scores"]["birth_time_known"])
        self.assertTrue(r["astronomical_events"])
        self.assertTrue(all(e["natal_id"] not in ("asc","mc") and e["natal_house"] is None for e in r["astronomical_events"]))
