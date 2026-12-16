# How often do public MCP servers change? (Dec 2026 Snapshot)

The Model Context Protocol (MCP) has produced thousands of open-source connectors in a short window, making it easy to assume most software tools now have a maintained, production-ready server. To see what the ecosystem actually looks like under the hood, we queried GitHub's public REST API for every non-fork repository dedicated to an MCP server, filtering out clients, SDKs, awesome-lists, gateways, and tutorials.

That left **1,464 dedicated public MCP server repositories**. We measured maintenance activity, ownership, licensing, and domain coverage across all 1,464, and ran a live `README` and `SECURITY.md` audit across the 100 most-starred servers on December 16, 2026.

**Interactive paper, figures & searchable appendix:** https://www.incredible.one/research/open-mcp-ecosystem-audit

## Summary of findings (n = 1,464 dedicated MCP servers)

- **Half of public MCP servers have gone quiet or been archived.** Exactly 731 of 1,464 repositories (49.9%) have not received a commit in more than 90 days or are already archived (94 archived, 511 dormant over 180 days, and 126 stale between 91 and 180 days). Only 566 (38.7%) had a push in the last 30 days.
- **Two-thirds are maintained by solo personal accounts, and 11.9% carry no license.** Personal GitHub accounts own 987 repositories (67.4%), compared with 477 owned by organizations (32.6%). Across the full set, 174 projects have no SPDX license file at all, defaulting to all-rights-reserved under copyright law.
- **Developer tooling outnumbers business software by more than 4 to 1.** Just 65 of 1,464 repositories (4.4%) target Business, Finance, Marketing, CRM, or ERP applications, compared with 288 (19.7%) covering Developer, Code, Browser, and DevOps stacks (another 744 fall into general or single-purpose utilities).
- **Even among the 100 most-starred servers, security documentation and OAuth lag.** Fifty-six of the top 100 have no `SECURITY.md` disclosure policy at the repository root. In setup instructions, 63% reference static API keys or environment tokens while 34% reference OAuth (26 mention both). Local `stdio` execution appears in 82% of READMEs and remote HTTP/SSE in 86% (73 mention both).

| Maintenance status (as of Dec 16, 2026) | Repositories | Share |
|---|---:|---:|
| Active (<= 30 days since last push) | 566 | 38.7% |
| Recent (31 to 90 days) | 167 | 11.4% |
| Stale (91 to 180 days) | 126 | 8.6% |
| Dormant (> 180 days) | 511 | 34.9% |
| Archived | 94 | 6.4% |

## Files & verification

- `data/mcp_servers_2026_12.csv` and `.json`: full 1,464-repository dataset.
- `data/top100_security_audit_2026_12.csv` and `.json`: live Top-100 `SECURITY.md`, transport, and auth signal audit.
- `summary.json` and `scripts/mine_mcp_github.py`: exact GitHub REST API collection script and counts.

---

## About this snapshot

- **Snapshot date:** December 16, 2026 (point-in-time archival snapshot).
- **Disclaimer:** Every field was measured from publicly accessible primary sources on December 16, 2026. Vendor policies, certifications, pricing, `robots.txt` rules, and extension manifests change over time; check the linked official URLs for current terms.
- **License:** Data under **CC-BY-4.0**, verification scripts under **MIT** (see `LICENSE`).
- **Publisher:** Published as open research by [Incredible](https://www.incredible.one/) (Norditech AB, Sweden), a desktop AI agent for Mac and Windows with SOC 2 Type II and ISO 27001 certification and a 7-day free trial.

