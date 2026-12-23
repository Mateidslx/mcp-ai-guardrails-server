# Changelog

## 0.4.0

- Added 10th MCP tool `check_disposable_email` (`GET /v1/email/check` — 12,729+ disposable domains, live DoH MX/SPF/DMARC, typo suggestions, and Gmail dot/`+tag` canonicalization).
- Extended `call_rapidapi` to support `GET` requests with URL-encoded query parameters.
- Added actionable `subscribe_free_basic` and `zero_key_sandbox` links on `HTTP 401/403` and missing-key responses.

## 0.3.1

- Added `mcp-name: io.github.Mateidslx/mcp-ai-guardrails-server` ownership verification marker to `README.md` for Official MCP Registry PyPI validation.
- Updated sandbox catalog reference to 20 APIs.

## 0.3.0
- Added PyPI packaging (`uvx mcp-ai-guardrails`) and `server.json` `packages` metadata for Official MCP Registry.
- Added hardened `Dockerfile`, `smithery.yaml`, `SECURITY.md`, and GitHub Actions CI (`unittest`, `build`, `twine check`).
- Glama tool definitions rated **A** (9 deterministic tools, remote-capable).

## 0.2.0
- Published to Official MCP Registry (`io.github.Mateidslx/mcp-ai-guardrails-server`) and indexed on Glama & TensorBlock.

## 0.1.0
- Initial release with 9 deterministic AI agent guardrail tools over RapidAPI.
