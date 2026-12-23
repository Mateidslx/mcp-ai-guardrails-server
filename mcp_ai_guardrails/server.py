#!/usr/bin/env python3
"""Stdio JSON-RPC 2.0 MCP Server exposing deterministic AI guardrails & compliance tools via RapidAPI."""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

TOOLS: dict[str, dict[str, Any]] = {
    "scan_prompt_injection": {
        "host": "llm-prompt-injection-firewall-token-cost-optimizer.p.rapidapi.com",
        "path": "/v2/tokens/prompt-injection-scan",
        "description": "Scan untrusted user prompts or RAG chunks for jailbreaks, system prompt extraction, or instruction override.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Prompt text to scan"},
                "strip_malicious_patterns": {"type": "boolean", "default": True},
            },
            "required": ["prompt"],
        },
    },
    "audit_sql_safety": {
        "host": "sql-security-guard-dialect-transpiler.p.rapidapi.com",
        "path": "/v2/sql/safety-audit",
        "description": "Audit Text-to-SQL queries for destructive DDL/DML and SQL injection before database execution.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sql": {"type": "string", "description": "SQL query to audit"},
                "enforce_readonly": {"type": "boolean", "default": True},
            },
            "required": ["sql"],
        },
    },
    "redact_pii_gdpr": {
        "host": "ai-prompt-pii-redaction-gdpr-sanitizer.p.rapidapi.com",
        "path": "/v2/privacy/redact",
        "description": "Detect and mask emails, phones, IBANs, credit cards, SSNs, and API keys before sending text to an LLM.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text or prompt to redact"},
                "mode": {"type": "string", "enum": ["reversible", "mask"], "default": "reversible"},
            },
            "required": ["text"],
        },
    },
    "repair_llm_json": {
        "host": "llm-json-repair-schema-patch-studio.p.rapidapi.com",
        "path": "/v2/json/repair-validate",
        "description": "Deterministically repair malformed JSON emitted by LLMs (fences, trailing commas, single quotes) and validate against JSON Schema.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "raw_text": {"type": "string", "description": "Malformed JSON or fenced snippet"},
                "strict_types": {"type": "boolean", "default": False},
            },
            "required": ["raw_text"],
        },
    },
    "verify_webhook_hmac": {
        "host": "webhook-signature-hmac-verifier-api.p.rapidapi.com",
        "path": "/v1/webhook/verify-hmac",
        "description": "Constant-time HMAC-SHA256/512 webhook signature verification with replay timestamp window.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "secret": {"type": "string"},
                "payload": {"type": "string"},
                "signature": {"type": "string"},
            },
            "required": ["secret", "payload", "signature"],
        },
    },
    "validate_eu_einvoice": {
        "host": "eu-e-invoice-factur-x-ubl-validator-api.p.rapidapi.com",
        "path": "/v2/einvoice/validate-ubl",
        "description": "Validate European B2B e-invoices (UBL 2.1, Factur-X, Peppol BIS 3.0, EN 16931) with XXE protection.",
        "inputSchema": {
            "type": "object",
            "properties": {"xml": {"type": "string", "description": "E-invoice XML content"}},
            "required": ["xml"],
        },
    },
    "extract_web_markdown": {
        "host": "ai-web-scraper-markdown-rag.p.rapidapi.com",
        "path": "/v2/rag/web-to-markdown",
        "description": "Extract clean LLM-ready Markdown from a public webpage URL with SSRF protection.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public HTTPS webpage URL"},
                "include_links": {"type": "boolean", "default": True},
            },
            "required": ["url"],
        },
    },
    "audit_ssl_dns_domain": {
        "host": "ssl-certificate-dns-domain-health-monitor-api.p.rapidapi.com",
        "path": "/v2/net/domain-health",
        "description": "Audit live TLS/SSL expiry, Cloudflare DoH DNS records, SPF/DMARC email posture, and HTTPS security headers for a public domain.",
        "inputSchema": {
            "type": "object",
            "properties": {"domain": {"type": "string", "description": "Public domain name (e.g. example.com)"}},
            "required": ["domain"],
        },
    },
    "extract_link_preview_seo": {
        "host": "link-preview-opengraph-seo-meta-extractor-api.p.rapidapi.com",
        "path": "/v2/meta/seo-audit",
        "description": "Extract OpenGraph tags, Twitter Cards, favicon, JSON-LD metadata, and calculate a 0-100 on-page SEO readiness score for a public URL.",
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Public http/https URL to inspect"}},
            "required": ["url"],
        },
    },
    "check_disposable_email": {
        "host": "disposable-email-mx-deliverability-validator-api.p.rapidapi.com",
        "path": "/v1/email/check",
        "method": "GET",
        "description": "Check an email address against 12,729+ disposable domains, live DoH MX/SPF/DMARC records, typo suggestions, and Gmail dot/+tag canonicalization.",
        "inputSchema": {
            "type": "object",
            "properties": {"email": {"type": "string", "description": "Email address to validate"}},
            "required": ["email"],
        },
    },
}


def call_rapidapi(host: str, path: str, arguments: dict[str, Any], method: str = "POST") -> dict[str, Any]:
    api_key = os.environ.get("RAPIDAPI_KEY", "").strip()
    slug = host.split(".")[0]
    if not api_key:
        return {
            "error": "RAPIDAPI_KEY environment variable is required.",
            "docs": f"https://rapidapi.com/MateiDeSaintLeger/api/{slug}",
            "subscribe_free_basic": f"https://rapidapi.com/MateiDeSaintLeger/api/{slug}/pricing",
            "zero_key_sandbox": "https://kai-docs.kai-apis.workers.dev/",
        }
    method_upper = method.upper()
    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": host,
        "User-Agent": "mcp-ai-guardrails-server/0.4.0",
    }
    if method_upper == "GET":
        qs = urllib.parse.urlencode(arguments)
        url = f"https://{host}{path}?{qs}" if qs else f"https://{host}{path}"
        data = None
    else:
        url = f"https://{host}{path}"
        data = json.dumps(arguments).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method_upper, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_payload = {
            "error": f"HTTP {exc.code}",
            "detail": exc.read().decode("utf-8", errors="replace")[:500],
        }
        if exc.code in (401, 403):
            err_payload["subscribe_free_basic"] = f"https://rapidapi.com/MateiDeSaintLeger/api/{slug}/pricing"
            err_payload["zero_key_sandbox"] = "https://kai-docs.kai-apis.workers.dev/"
        return err_payload
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"error": "Upstream network error", "detail": str(exc)[:200]}
    except json.JSONDecodeError:
        return {"error": "Invalid JSON response from upstream API"}

def handle_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    req_id = msg.get("id")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "mcp-ai-guardrails-server", "version": "0.4.0"},
            },
        }
    if method == "tools/list":
        tool_list = [
            {"name": name, "description": spec["description"], "inputSchema": spec["inputSchema"]}
            for name, spec in TOOLS.items()
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tool_list}}
    if method == "tools/call":
        params = msg.get("params") or {}
        name = params.get("name")
        spec = TOOLS.get(name)
        if not spec:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool: {name}"}}
        res = call_rapidapi(spec["host"], spec["path"], params.get("arguments") or {}, method=spec.get("method", "POST"))
        is_err = isinstance(res, dict) and "error" in res
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2)}], "isError": is_err},
        }
    if method and method.startswith("notifications/"):
        return None
    if req_id is not None:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return None


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            sys.stdout.flush()
            continue
        if not isinstance(msg, dict):
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
