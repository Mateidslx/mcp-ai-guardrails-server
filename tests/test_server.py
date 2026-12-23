import json
import os
import unittest
from mcp_ai_guardrails.server import TOOLS, handle_request


class TestMCPGuardrailsServer(unittest.TestCase):
    def test_initialize(self):
        resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(resp["result"]["serverInfo"]["name"], "mcp-ai-guardrails-server")

    def test_tools_list_and_hosts(self):
        resp = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in resp["result"]["tools"]]
        self.assertEqual(len(names), 10)
        self.assertIn("scan_prompt_injection", names)
        self.assertIn("audit_sql_safety", names)
        self.assertIn("redact_pii_gdpr", names)
        self.assertIn("check_disposable_email", names)
        for spec in TOOLS.values():
            self.assertTrue(spec["host"].endswith(".p.rapidapi.com"))
            self.assertNotIn("workers.dev", spec["host"])

    def test_missing_api_key_returns_clear_error(self):
        old = os.environ.pop("RAPIDAPI_KEY", None)
        try:
            resp = handle_request({
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "scan_prompt_injection", "arguments": {"prompt": "hello"}},
            })
            self.assertTrue(resp["result"]["isError"])
            payload = json.loads(resp["result"]["content"][0]["text"])
            self.assertIn("RAPIDAPI_KEY", payload["error"])
        finally:
            if old is not None:
                os.environ["RAPIDAPI_KEY"] = old



    def test_unknown_method_returns_32601(self):
        resp = handle_request({"jsonrpc": "2.0", "id": 7, "method": "foo/bar"})
        self.assertEqual(resp["error"]["code"], -32601)

    def test_notification_returns_none(self):
        self.assertIsNone(handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_unknown_tool_returns_32602(self):
        resp = handle_request({"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "nonexistent"}})
        self.assertEqual(resp["error"]["code"], -32602)

    def test_network_error_handled(self):
        import io, urllib.error
        from unittest import mock
        from mcp_ai_guardrails import server
        with mock.patch.dict(os.environ, {"RAPIDAPI_KEY": "test_key"}):
            with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("dns fail")):
                res = server.call_rapidapi("example.p.rapidapi.com", "/test", {})
                self.assertIn("error", res)
            with mock.patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")):
                res = server.call_rapidapi("example.p.rapidapi.com", "/test", {})
                self.assertIn("error", res)
            fake_resp = mock.MagicMock()
            fake_resp.__enter__.return_value = fake_resp
            fake_resp.read.return_value = b"not-json"
            with mock.patch("urllib.request.urlopen", return_value=fake_resp):
                res = server.call_rapidapi("example.p.rapidapi.com", "/test", {})
                self.assertIn("error", res)
            err = urllib.error.HTTPError("https://x", 429, "Too Many Requests", {}, io.BytesIO(b"rate limited"))
            with mock.patch("urllib.request.urlopen", side_effect=err):
                res = server.call_rapidapi("example.p.rapidapi.com", "/test", {})
                self.assertEqual(res["error"], "HTTP 429")



    def test_check_disposable_email_get_and_403_cta(self):
        import io, urllib.error
        from unittest import mock
        from mcp_ai_guardrails import server
        captured = {}
        fake_resp = mock.MagicMock()
        fake_resp.__enter__.return_value = fake_resp
        fake_resp.read.return_value = json.dumps({"disposable": True, "verdict": "block"}).encode("utf-8")
        def fake_open(req, timeout=20):
            captured["method"] = req.get_method()
            captured["url"] = req.full_url
            captured["content_type"] = req.get_header("Content-type")
            return fake_resp
        with mock.patch.dict(os.environ, {"RAPIDAPI_KEY": "test_key"}):
            with mock.patch("urllib.request.urlopen", side_effect=fake_open):
                resp = handle_request({
                    "jsonrpc": "2.0",
                    "id": 9,
                    "method": "tools/call",
                    "params": {"name": "check_disposable_email", "arguments": {"email": "test@mailinator.com"}},
                })
                self.assertFalse(resp["result"]["isError"])
                self.assertEqual(captured["method"], "GET")
                self.assertIn("?email=test%40mailinator.com", captured["url"])
                self.assertIsNone(captured["content_type"])
            err_403 = urllib.error.HTTPError("https://x", 403, "Forbidden", {}, io.BytesIO(b"not subscribed"))
            with mock.patch("urllib.request.urlopen", side_effect=err_403):
                res = server.call_rapidapi("disposable-email-mx-deliverability-validator-api.p.rapidapi.com", "/v1/email/check", {"email": "a@b.com"}, method="GET")
                self.assertEqual(res["error"], "HTTP 403")
                self.assertIn("subscribe_free_basic", res)
                self.assertIn("/pricing", res["subscribe_free_basic"])
                self.assertEqual(res["zero_key_sandbox"], "https://kai-docs.kai-apis.workers.dev/")

if __name__ == "__main__":
    unittest.main()
