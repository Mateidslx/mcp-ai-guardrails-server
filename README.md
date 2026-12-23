# MCP AI Guardrails Server

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-mateidslx-mcp-ai-guardrails-server-5d64baa4/badge.svg)](https://www.tensorblock.co/mcp/servers/github-mateidslx-mcp-ai-guardrails-server-5d64baa4)

Zero-dependency Python **Model Context Protocol (MCP)** server adding **9 deterministic security, compliance, and RAG guardrails** to **Claude Desktop**, **Cursor**, **Windsurf**, and **Antigravity** via RapidAPI (free tiers included on every tool).

- **Developer Portal**: https://kai-docs.kai-apis.workers.dev
- **TensorBlock MCP Index**: [https://www.tensorblock.co/mcp/servers/github-mateidslx-mcp-ai-guardrails-server-5d64baa4](https://www.tensorblock.co/mcp/servers/github-mateidslx-mcp-ai-guardrails-server-5d64baa4)
- **Official MCP Registry**: `io.github.Mateidslx/mcp-ai-guardrails-server` ([API record](https://registry.modelcontextprotocol.io/v0/servers?search=mcp-ai-guardrails-server))
- **Benchmarks & Guide**: [Zero-Chromium OG API (111 ms) + 9 Deterministic MCP Guardrails](https://dev.to/mateidslx/how-i-built-a-zero-chromium-dynamic-og-image-api-111-ms-9-deterministic-mcp-guardrails-for-ai-3o05)

## Included MCP Tools

| MCP Tool | Purpose | RapidAPI Basic Free Tier |
| :--- | :--- | :--- |
| `scan_prompt_injection` | Detect & strip jailbreaks and prompt injections | [LLM Prompt Injection Firewall](https://rapidapi.com/MateiDeSaintLeger/api/llm-prompt-injection-firewall-token-cost-optimizer) |
| `audit_sql_safety` | Static AST guardrail blocking destructive Text-to-SQL | [SQL Security Guard](https://rapidapi.com/MateiDeSaintLeger/api/sql-security-guard-dialect-transpiler) |
| `redact_pii_gdpr` | Mask emails, phones, IBANs, cards & secrets before LLM calls | [AI Prompt PII Redaction](https://rapidapi.com/MateiDeSaintLeger/api/ai-prompt-pii-redaction-gdpr-sanitizer) |
| `repair_llm_json` | Repair broken LLM JSON & validate JSON Schema | [LLM JSON Repair Studio](https://rapidapi.com/MateiDeSaintLeger/api/llm-json-repair-schema-patch-studio) |
| `verify_webhook_hmac` | Constant-time HMAC-SHA256/512 webhook verification | [Webhook HMAC Verifier](https://rapidapi.com/MateiDeSaintLeger/api/webhook-signature-hmac-verifier-api) |
| `validate_eu_einvoice` | Validate EU UBL 2.1 / Factur-X / EN 16931 invoices | [EU E-Invoice Validator](https://rapidapi.com/MateiDeSaintLeger/api/eu-e-invoice-factur-x-ubl-validator-api) |
| `extract_web_markdown` | Convert public web pages to clean RAG Markdown | [AI Web Scraper & Markdown RAG](https://rapidapi.com/MateiDeSaintLeger/api/ai-web-scraper-markdown-rag) |
| `audit_ssl_dns_domain` | Live SSL expiry, DNS & SPF/DMARC domain health audit | [SSL & Domain Health API](https://rapidapi.com/MateiDeSaintLeger/api/ssl-certificate-dns-domain-health-monitor-api) |
| `extract_link_preview_seo` | OpenGraph, JSON-LD link preview & 0-100 SEO audit | [Link Preview & SEO API](https://rapidapi.com/MateiDeSaintLeger/api/link-preview-opengraph-seo-meta-extractor-api) |

## Install & Run (60 Seconds)

```bash
pip install git+https://github.com/Mateidslx/mcp-ai-guardrails-server.git
```

Add to **Claude Desktop** (`claude_desktop_config.json`) or **Cursor** (`~/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "ai-guardrails": {
      "command": "mcp-ai-guardrails",
      "env": {
        "RAPIDAPI_KEY": "YOUR_RAPIDAPI_KEY"
      }
    }
  }
}
```

## Glama MCP Server Listing

[![Mateidslx/mcp-ai-guardrails-server MCP server](https://glama.ai/mcp/servers/Mateidslx/mcp-ai-guardrails-server/badges/score.svg)](https://glama.ai/mcp/servers/Mateidslx/mcp-ai-guardrails-server)

Try this server on [Glama](https://glama.ai/mcp/servers/Mateidslx/mcp-ai-guardrails-server) before installing it locally:

- browse the server's tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector)

## License

MIT

**Live Zero-Key Edge Sandbox & 20-API Catalog:** https://kai-docs.kai-apis.workers.dev/

mcp-name: io.github.Mateidslx/mcp-ai-guardrails-server
