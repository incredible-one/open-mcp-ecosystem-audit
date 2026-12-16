# State of the Open MCP Server Ecosystem (Dec 2026 Snapshot)

An open, reproducible audit of **1,464 dedicated public Model Context Protocol (MCP) server repositories** on GitHub—plus a live `README` & `SECURITY.md` security/transport audit of the **100 most-starred MCP servers**—collected directly via the official GitHub REST API on **December 16, 2026**.

**Interactive report, charts & top-100 audit table:** https://www.incredible.one/research/open-mcp-ecosystem-audit

## Key aggregate findings (n = 1,464 dedicated public MCP servers)

- **49.9% (731 / 1,464)** have had **no commits in >90 days or are archived** (41.3% / 605 dormant >180 days or archived).
- **67.4% (987 / 1,464)** are maintained by **individual personal GitHub accounts** rather than organizations (32.6% org-owned).
- **11.9% (174 / 1,464)** have **no open-source license** (`NONE`, default all-rights-reserved).
- **Only 4.4% (65 / 1,464)** target Business, Finance, Marketing, CRM & ERP—compared to **19.7% (288)** targeting Developer, Code, Browser & DevOps tools.
- **Top-100 most-starred MCP server security & transport audit:**
  - **56% (56 / 100)** have **no `SECURITY.md`** disclosure policy.
  - **63%** reference static API keys/tokens/env secrets in setup docs, while **34%** reference OAuth.
  - **82%** support local `stdio` execution and **86%** reference remote HTTP/SSE transport.

### Maintenance breakdown

| Status (as of 2026-12-16) | Repos | Share |
|---|---:|---:|
| Active (<=30d) | 566 | 38.7% |
| Dormant (>180d) | 511 | 34.9% |
| Recent (31-90d) | 167 | 11.4% |
| Stale (91-180d) | 126 | 8.6% |
| Archived | 94 | 6.4% |

### Category distribution

| Category | Repos | Share |
|---|---:|---:|
| Other / General Utility | 744 | 50.8% |
| Developer, Code, Browser & DevOps | 288 | 19.7% |
| Search, Web, Docs & Knowledge | 145 | 9.9% |
| Design, Media, 3D, Geo & Smart Home | 78 | 5.3% |
| Business, Finance, Marketing, CRM & ERP | 65 | 4.4% |
| Databases & Data Warehouses | 57 | 3.9% |
| Communication & Social | 52 | 3.6% |
| Crypto, Stocks & Market Data | 35 | 2.4% |

## Files

- `data/mcp_servers_2026_12.csv` & `.json` — Full 1,464-repo dataset (public GitHub API metadata)
- `data/top100_security_audit_2026_12.csv` & `.json` — Top-100 `SECURITY.md`, transport, and auth signal audit
- `summary.json` — Aggregate counts
- `scripts/mine_mcp_github.py` — Exact GitHub REST API collection script

## Methodology

1. Collected directly from GitHub's official public REST API (`GET /search/repositories`, `GET /repos/{owner}/{repo}/readme`, `GET /repos/{owner}/{repo}/contents/SECURITY.md`) on December 16, 2026.
2. Filtered strictly to non-fork public repositories explicitly containing `mcp` in their repository name, excluding SDKs, clients, awesome-lists, gateways, courses, and general apps that only mention MCP in passing.

---

## About this snapshot

- **Snapshot date:** December 16, 2026 (point-in-time archival snapshot).
- **Disclaimer:** All fields were recorded directly from publicly accessible primary documentation live on December 16, 2026. Vendor policies, certifications, subprocessors, pricing, and API tiers change over time—always consult each vendor's linked official documentation for current terms.
- **License:** Data under **CC-BY-4.0**, verification scripts under **MIT** (see `LICENSE`).
- **Publisher:** Published as open research by [Incredible](https://www.incredible.one/) (Norditech AB, Sweden), a desktop AI agent for Mac and Windows (SOC 2 Type II, ISO 27001, 7-day free trial).

