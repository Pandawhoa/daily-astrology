import unittest
from datetime import date
from src.weekly import flowers,week_bounds

class WeeklyTests(unittest.TestCase):
    def test_rating_boundaries(self):
        for delta,expected in [(-100,1),(-21,1),(-20,2),(-8,2),(-7,3),(0,3),(7,3),(8,4),(20,4),(21,5),(100,5)]:
            self.assertEqual(flowers({"support":max(0,delta),"challenge":max(0,-delta)}),expected)
        self.assertIsNone(flowers({"support":0,"challenge":0},False))
    def test_week_bounds(self):
        self.assertEqual(week_bounds(date(2026,12,7)),(date(2026,12,7),date(2026,12,13)))
        self.assertEqual(week_bounds(date(2027,1,1)),(date(2026,12,28),date(2027,1,3)))
