import os
import re
import json
import unittest
from unittest.mock import patch
from app import create_app
from src.ai_provider import OpenAIProvider, configured_provider

class PrivateTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{"APP_PRIVATE":"1","APP_PASSWORD":"test-only-password-not-real","APP_SECRET_KEY":"test-only-secret-not-real-1234567890","AI_ENABLED":"0"},clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.app=create_app()
        self.client=self.app.test_client()
        self.auth=("owner","test-only-password-not-real")
    def test_private_and_health(self):
        self.assertEqual(self.client.get("/").status_code,401)
        self.assertEqual(self.client.get("/health").status_code,200)
        r=self.client.get("/",auth=self.auth,base_url="https://localhost")
        self.assertEqual(r.status_code,200)
        self.assertIn("Secure",r.headers["Set-Cookie"])
        self.assertEqual(r.headers["X-Frame-Options"],"DENY")
    def test_csrf(self):
        self.assertEqual(self.client.post("/",auth=self.auth,base_url="https://localhost").status_code,403)
        r=self.client.get("/",auth=self.auth,base_url="https://localhost")
        token=re.search(r'name="csrf" value="([^"]+)"',r.get_data(as_text=True)).group(1)
        self.assertEqual(self.client.post("/",auth=self.auth,base_url="https://localhost",data={"csrf":token}).status_code,200)
    def test_rate_limit(self):
        for _ in range(30):
            self.assertEqual(self.client.get("/").status_code,401)
        self.assertEqual(self.client.get("/").status_code,429)
    def test_fail_closed(self):
        with patch.dict(os.environ,{"APP_PASSWORD":""}):
            with self.assertRaises(RuntimeError):
                create_app()
    def test_ai_disabled(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":"dummy"}):
            self.assertIsNone(configured_provider())
        self.assertNotIn('name="use_ai"',self.client.get("/",auth=self.auth).get_data(as_text=True))

class ProviderTests(unittest.TestCase):
    def test_payload_and_limit(self):
        class Reply:
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def read(self,n):
                return json.dumps({"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"{}"}]}]}).encode()
        calls=[]
        def transport(req,timeout):
            calls.append(json.loads(req.data))
            self.assertEqual(timeout,25)
            return Reply()
        p=OpenAIProvider("dummy",daily_limit=1,transport=transport)
        self.assertEqual(p("prompt","context"),"{}")
        self.assertFalse(calls[0]["store"])
        self.assertEqual(calls[0]["max_output_tokens"],2200)
        with self.assertRaises(RuntimeError):
            p("prompt","context")
        self.assertEqual(len(calls),1)
    def test_input_limit(self):
        p=OpenAIProvider("dummy",transport=lambda *_:self.fail("network called"))
        with self.assertRaises(ValueError):
            p("x","a"*48001)

class PublicRenderTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{"RENDER":"true","APP_PRIVATE":"0","APP_PASSWORD":"","APP_SECRET_KEY":"","AI_ENABLED":"1","OPENAI_API_KEY":"dummy"},clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.app=create_app()
        self.client=self.app.test_client()
    def test_public_home_and_headers(self):
        r=self.client.get("/",base_url="https://localhost")
        self.assertEqual(r.status_code,200)
        self.assertNotIn("WWW-Authenticate",r.headers)
        self.assertIn("Secure",r.headers["Set-Cookie"])
        self.assertIn("Strict-Transport-Security",r.headers)
        self.assertNotIn('name="use_ai"',r.get_data(as_text=True))
    def test_public_cannot_force_ai(self):
        data={"birth_date":"2000-01-01","birth_time":"12:00","city":"taipei","report_date":"2026-12-07","report_zone":"Asia/Taipei","use_ai":"1"}
        with patch("app.daily_report") as report:
            report.side_effect=ValueError("synthetic")
            r=self.client.post("/",data=data,base_url="https://localhost")
            self.assertEqual(r.status_code,200)
            report.assert_called_once()
            self.assertIsNone(report.call_args.kwargs["provider"])
    def test_public_rate_limit(self):
        for _ in range(12):
            self.assertEqual(self.client.post("/").status_code,200)
        self.assertEqual(self.client.post("/").status_code,429)
