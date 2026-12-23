# Security Policy

## Reporting a Vulnerability
Please report security issues privately via GitHub Security Advisories (`Mateidslx/mcp-ai-guardrails-server/security/advisories/new`).

## Security Guarantees
- **Zero-dependency stdlib runtime**: uses only Python's standard library (`urllib`, `json`, `os`) with strict `20s` HTTP timeouts.
- **No `eval` / `exec` / shell execution**: all inputs are serialized strictly as JSON payloads to RapidAPI HTTPS endpoints.
- **Secret hygiene**: `RAPIDAPI_KEY` is read exclusively from environment variables and never logged or returned in tool outputs.
