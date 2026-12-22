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
        self.assertEqual(len(names), 7)
        self.assertIn("scan_prompt_injection", names)
        self.assertIn("audit_sql_safety", names)
        self.assertIn("redact_pii_gdpr", names)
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


if __name__ == "__main__":
    unittest.main()
