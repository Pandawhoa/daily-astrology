import unittest
from app import create_app

class WebTests(unittest.TestCase):
    def setUp(self):
        self.client=create_app().test_client()
        self.data={"birth_date":"2000-01-01","birth_time":"12:00","city":"taipei","report_date":"2026-12-07","report_zone":"Asia/Taipei"}
    def test_home(self):
        r=self.client.get("/")
        self.assertEqual(r.status_code,200)
        self.assertIn("每日星象指南".encode(),r.data)
        self.assertEqual(r.headers["Cache-Control"],"no-store")
    def test_known(self):
        r=self.client.post("/",data=self.data)
        self.assertEqual(r.status_code,200)
        self.assertIn("星象依據".encode(),r.data)
        self.assertNotIn("計算暫時失敗".encode(),r.data)
    def test_unknown(self):
        r=self.client.post("/",data=dict(self.data,unknown="1",birth_time=""))
        self.assertIn("星象依據".encode(),r.data)
        self.assertIn("出生時間未知".encode(),r.data)
    def test_bad_zone(self):
        r=self.client.post("/",data=dict(self.data,report_zone="INVALID"))
        self.assertIn("無法計算".encode(),r.data)
