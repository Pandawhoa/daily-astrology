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

    def test_evidence_links(self):
        import re
        r=self.client.post("/",data=self.data)
        html=r.get_data(as_text=True)
        links=re.findall(r'href="#event-([^"]+)"',html)
        self.assertTrue(links)
        for key in links:
            self.assertIn('id="event-'+key+'"',html)
        self.assertIn("行運",html)
        self.assertIn("代表時間",html)
        self.assertIn("+0800",html)

    def test_local_time_conversion(self):
        app=create_app()
        f=app.jinja_env.filters["local_time"]
        self.assertEqual(f("2026-12-07T18:00:00+00:00","Asia/Taipei"),"2026-12-08 02:00:00 +0800")

    def test_editorial_layout(self):
        html=self.client.post("/",data=self.data).get_data(as_text=True)
        self.assertIn('<section class="hero">',html)
        self.assertIn('<details id="technical">',html)
        self.assertNotIn('<details id="technical" open',html)
        self.assertLess(html.index('今日運勢'),html.index('整體助力'))
        self.assertIn('調整出生資訊或運勢日期',html)

    def test_taiwan_editorial_design(self):
        html=self.client.post("/",data=self.data).get_data(as_text=True)
        self.assertIn('class="edition-date"',html)
        self.assertIn('class="domain-heading"',html)
        self.assertIn('class="closing"',html)
        self.assertIn("值得留意",html)
        self.assertIn('<details id="technical">',html)

    def test_uploaded_art(self):
        home=self.client.get("/")
        self.assertIn("img-src 'self'",home.headers["Content-Security-Policy"])
        self.assertIn(b'/static/art/input-hero.webp',home.data)
        report=self.client.post("/",data=self.data)
        self.assertIn(b'/static/art/report-hero.webp',report.data)
        for name in ("report-hero","input-hero","paper","paper-accent","work","finance","relationship","social","wellbeing"):
            with self.subTest(name=name):
                asset=self.client.get("/static/art/"+name+".webp")
                self.assertEqual(asset.status_code,200)
                self.assertEqual(asset.mimetype,"image/webp")
                self.assertEqual(asset.data[:4],b"RIFF")
                self.assertEqual(asset.data[8:12],b"WEBP")
                asset.close()

    def test_date_navigation_and_week(self):
        html=self.client.post("/",data=self.data).get_data(as_text=True)
        self.assertIn("前一日",html)
        self.assertIn('class="plum-rating"',html)
        next_day=self.client.post("/",data=dict(self.data,nav="next",view="day")).get_data(as_text=True)
        self.assertIn('datetime="2026-12-08"',next_day)
        week=self.client.post("/",data=dict(self.data,nav="week",view="day")).get_data(as_text=True)
        self.assertIn("2026-12-07 ～ 2026-12-13",week)
        self.assertIn("本週提醒",week)
        self.assertIn("前一週",week)

    def test_privacy_notice_and_fresh_query(self):
        home=self.client.get("/")
        self.assertIn("安心使用・隱私說明",home.get_data(as_text=True))
        self.assertIn('autocomplete="off"',home.get_data(as_text=True))
        result=self.client.post("/",data=self.data)
        self.assertIn("結束本次查詢・清空頁面資料",result.get_data(as_text=True))
        self.assertEqual(result.headers["Cache-Control"],"no-store")
        with self.client.session_transaction() as session:
            self.assertNotIn("birth_date",session)
            self.assertNotIn("birth_time",session)
            self.assertNotIn("city",session)
        fresh=self.client.get("/").get_data(as_text=True)
        self.assertNotIn('value="2000-01-01"',fresh)

    def test_public_asset_cache_only(self):
        self.assertEqual(self.client.get("/").headers["Cache-Control"],"no-store")
        self.assertEqual(self.client.get("/static/art/paper.webp").headers["Cache-Control"],"public, max-age=86400")
        self.assertEqual(self.client.post("/",data=self.data).headers["Cache-Control"],"no-store")
