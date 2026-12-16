# Open MCP Server Ecosystem Audit (December 2026 Snapshot)

Reproducible GitHub REST API census of **6,713 dedicated public Model Context Protocol (MCP) server repositories** (2+ stars, non-fork, excluding SDKs/clients/awesome-lists/gateways/tutorials) plus a live **Top-500** security, transport, and authentication audit (verified December 16, 2026).

Full interactive report and downloadable figures: https://www.incredible.one/research/open-mcp-ecosystem-audit

## Key Aggregate Findings (n = 6,713 + Top-500 Deep Audit)

- **Maintenance decay:** **4,071 of 6,713 (60.6%)** are stale (>90 days since last push) or archived, including 3,444 (51.3%) dormant for over 180 days or archived. Only 1,866 (27.8%) saw a commit in the past 30 days.
- **Solo ownership and missing licenses:** 4,948 of 6,713 (**73.7%**) are maintained under personal individual GitHub accounts rather than organizations (1,765, or 26.3%). 1,488 (**22.2%**) ship with no open-source license file at all.
- **Developer skew:** Developer, code, browser, and DevOps servers make up 1,733 repos (25.8%), compared with just **348 (5.2%)** targeting Business, Finance, CRM, or ERP software (a 5-to-1 ratio).
- **Top-500 live security & auth audit:** Stepping out from the top 100 (43% SECURITY.md) to the top 500, **356 of 500 (71.2%)** lack a `SECURITY.md` file (checked at both repo root and `.github/SECURITY.md`). **296 (59.2%)** document static API keys, tokens, or env secrets in setup docs versus **120 (24.0%)** mentioning OAuth (93 mention both). Local stdio (388, 77.6%) and remote HTTP/SSE (404, 80.8%) overlap heavily (325 mention both).

## Files

- `data/open_mcp_servers_2026_12.csv` (all 6,713 repositories)
- `data/open_mcp_top500_security_2026_12.csv` & `.json` (Top-500 deep audit)
- `data/summary.json`
- `scripts/mine_mcp_scale.py`

## Scope and License

Point-in-time archival snapshot taken December 16, 2026 via the public GitHub REST API (zero internal Incredible user data).

Dataset licensed under **CC-BY-4.0**; scripts under **MIT** (attribution to Incredible, https://www.incredible.one/research/open-mcp-ecosystem-audit).
