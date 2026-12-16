import json, subprocess, time, csv, re, base64
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter

OUT_DIR = Path("/Users/philip/.gemini/antigravity-cli/brain/ddc33485-adf0-44cd-a02a-526ad4fb2bf9/scratch/research-datasets/study4_mcp")

def gh_api(endpoint, params=None):
    cmd = ["gh", "api", "-X", "GET", endpoint]
    if params:
        for k, v in params.items():
            cmd.extend(["-f", f"{k}={v}"])
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return None
    return json.loads(res.stdout)

def gh_search(query, pages=10):
    items = []
    for p in range(1, pages + 1):
        data = gh_api("search/repositories", {
            "q": query, "sort": "stars", "order": "desc", "per_page": "100", "page": str(p)
        })
        if not data:
            time.sleep(2)
            continue
        batch = data.get("items", [])
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 100:
            break
        time.sleep(0.6)
    return items

# Dedicated MCP server queries across star bands so we get true MCP servers (not general apps that mention mcp)
q1 = gh_search("mcp-server in:name is:public fork:false stars:>=5", pages=10)
q2 = gh_search("mcp in:name server in:description is:public fork:false stars:>=10", pages=10)
q3 = gh_search("topic:mcp-server mcp in:name is:public fork:false stars:>=5", pages=5)

EXCLUDE_NAME_PATTERNS = [
    r"awesome", r"sdk$", r"-sdk", r"client", r"inspector", r"gateway", r"proxy",
    r"framework", r"boilerplate", r"template", r"starter", r"tutorial", r"example",
    r"fastmcp", r"mcp-use", r"mcp-hub", r"mcp-manager", r"mcp-cli", r"mcp-bridge",
    r"mcp-agent", r"registry", r"catalog", r"directory", r"marketplace", r"router",
    r"awesome", r"skills", r"prompts", r"benchmarks", r"eval"
]

def is_dedicated_mcp_server(r):
    name = r["name"].lower()
    desc = (r.get("description") or "").lower()
    # Must explicitly have mcp in repo name
    if "mcp" not in name:
        return False
    for pat in EXCLUDE_NAME_PATTERNS:
        if re.search(pat, name):
            return False
    # Exclude pure SDKs / clients / awesome lists / tutorials in description
    if any(bad in desc for bad in ["awesome list", "curated list", "official sdk", "mcp client", "client for mcp", "framework for building mcp", "build mcp servers"]):
        return False
    return True

by_id = {}
for r in q1 + q2 + q3:
    if is_dedicated_mcp_server(r):
        by_id[r["id"]] = r

repos = sorted(by_id.values(), key=lambda x: -x["stargazers_count"])
print(f"Filtered dedicated MCP server repos: {len(repos)}")

now = datetime(2026, 12, 16, tzinfo=timezone.utc)

CATEGORIES = [
    ("Business, Finance, CRM & ERP", [
        r"\bstripe\b", r"\bsalesforce\b", r"\bhubspot\b", r"\bzendesk\b", r"\bintercom\b",
        r"\bshopify\b", r"\bwoocommerce\b", r"\bquickbooks\b", r"\bxero\b", r"\bfortnox\b",
        r"\bnetsuite\b", r"\bsap\b", r"\bodoo\b", r"\berp\b", r"\bcrm\b", r"\binvoic",
        r"\baccount", r"\bbookkeep", r"\bpayroll\b", r"\brecruit", r"\bexcel\b", r"\bspreadsheet",
        r"\bgoogle sheets\b", r"\bpowerpoint\b", r"\bpptx\b", r"\bdocx\b", r"\bairtable\b",
        r"\basana\b", r"\btrello\b", r"\bmonday\.com\b", r"\bclickup\b", r"\bpipedrive\b",
        r"\bbilling\b", r"\becommerce\b", r"\blogistics\b", r"\bfreight\b", r"\breal estate\b",
        r"\bpaypal\b", r"\bplaid\b", r"\bbrex\b", r"\bworkday\b", r"\bservicenow\b", r"\bfreshdesk\b",
        r"\bgoogle workspace\b", r"\bmicrosoft 365\b", r"\boffice 365\b", r"\bsharepoint\b", r"\bgoogle drive\b"
    ]),
    ("Communication & Social", [
        r"\bslack\b", r"\bdiscord\b", r"\btelegram\b", r"\bwhatsapp\b", r"\bmicrosoft teams\b",
        r"\bgmail\b", r"\boutlook\b", r"\bemail\b", r"\bimap\b", r"\bcalendar\b", r"\bzoom\b",
        r"\btwitter\b", r"\blinkedin\b", r"\bbluesky\b", r"\breddit\b", r"\bwechat\b", r"\bfeishu\b",
        r"\blark\b", r"\bdingtalk\b", r"\bimessage\b", r"\bsms\b", r"\btwilio\b"
    ]),
    ("Databases & Data Warehouses", [
        r"\bpostgres", r"\bmysql\b", r"\bsqlite\b", r"\bmongodb\b", r"\bredis\b", r"\bsnowflake\b",
        r"\bbigquery\b", r"\bclickhouse\b", r"\bduckdb\b", r"\belasticsearch\b", r"\bqdrant\b",
        r"\bpinecone\b", r"\bmilvus\b", r"\bneo4j\b", r"\bsql\b", r"\bdatabase\b", r"\bdbt\b",
        r"\bdatabricks\b", r"\bchroma\b", r"\bweaviate\b", r"\bsupabase\b", r"\bneon\b", r"\bturso\b"
    ]),
    ("Crypto, Stocks & Market Data", [
        r"\bcrypto\b", r"\bbitcoin\b", r"\bsolana\b", r"\bethereum\b", r"\bweb3\b", r"\bdefi\b",
        r"\bbinance\b", r"\bcoinbase\b", r"\bstock\b", r"\btrading\b", r"\byahoo finance\b",
        r"\balpha vantage\b", r"\bpolymarket\b", r"\bblockchain\b", r"\bwallet\b", r"\bfinancial market\b",
        r"\bsec edgar\b", r"\bequity\b", r"\bforex\b"
    ]),
    ("Search, Web, Docs & Knowledge", [
        r"\bsearch\b", r"\bscrap", r"\bcrawl", r"\bbrave\b", r"\bexa\b", r"\btavily\b",
        r"\bperplexity\b", r"\bfirecrawl\b", r"\bwikipedia\b", r"\barxiv\b", r"\bpubmed\b",
        r"\byoutube\b", r"\brss\b", r"\brag\b", r"\bmemory\b", r"\bknowledge\b", r"\bobsidian\b",
        r"\bnotion\b", r"\bconfluence\b", r"\bpdf\b", r"\bdocumentation\b", r"\bcontext7\b", r"\bfetch\b"
    ]),
    ("Design, Media, 3D & Smart Home", [
        r"\bfigma\b", r"\bblender\b", r"\bunity\b", r"\bgodot\b", r"\bunreal\b", r"\bspotify\b",
        r"\bmusic\b", r"\baudio\b", r"\bvideo\b", r"\bimage\b", r"\bffmpeg\b", r"\bcanva\b",
        r"\bhome assistant\b", r"\bsmart home\b", r"\biot\b", r"\b3d\b", r"\bcad\b", r"\bminecraft\b",
        r"\bphotoshop\b", r"\bdraw\.io\b", r"\bmermaid\b", r"\bexcalidraw\b", r"\bchart\b", r"\bableton\b"
    ]),
    ("Developer, Code, Browser & DevOps", [
        r"\bgithub\b", r"\bgitlab\b", r"\bgit\b", r"\bdocker\b", r"\bkubernetes\b", r"\bk8s\b",
        r"\baws\b", r"\bgcp\b", r"\bazure\b", r"\bterraform\b", r"\bvscode\b", r"\bcursor\b",
        r"\bxcode\b", r"\bandroid\b", r"\bios\b", r"\bplaywright\b", r"\bpuppeteer\b", r"\bselenium\b",
        r"\bchrome\b", r"\bbrowser\b", r"\bdevtools\b", r"\bterminal\b", r"\bshell\b", r"\bssh\b",
        r"\bfilesystem\b", r"\bjira\b", r"\blinear\b", r"\bsentry\b", r"\bdatadog\b", r"\bgrafana\b",
        r"\bprometheus\b", r"\bvercel\b", r"\bcloudflare\b", r"\bnetlify\b", r"\bfirebase\b",
        r"\bcode\b", r"\bcodebase\b", r"\bcompiler\b", r"\bdebug\b", r"\btest", r"\blsp\b",
        r"\bida\b", r"\bghidra\b", r"\bsecurity\b", r"\bpentest\b", r"\bopenapi\b", r"\bswagger\b",
        r"\bpostman\b", r"\bgraphql\b", r"\bapi\b", r"\bn8n\b", r"\bdesktop\b", r"\bmacos\b", r"\bwindows\b"
    ]),
]

def classify(r):
    text = f"{r['name']} {r.get('description') or ''} {' '.join(r.get('topics') or [])}".lower()
    for cat, pats in CATEGORIES:
        if any(re.search(p, text) for p in pats):
            return cat
    return "Other / Niche Utility"

rows = []
for r in repos:
    pushed = datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
    created = datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
    days_since_push = max(0, (now - pushed).days)
    lic = (r.get("license") or {}).get("spdx_id") or "NONE"
    if lic == "NOASSERTION":
        lic = "CUSTOM/NOASSERTION"
    rows.append({
        "full_name": r["full_name"],
        "html_url": r["html_url"],
        "owner_type": (r.get("owner") or {}).get("type", "Unknown"),
        "stars": r["stargazers_count"],
        "forks": r["forks_count"],
        "open_issues": r["open_issues_count"],
        "language": r.get("language") or "Unspecified",
        "license": lic,
        "archived": r.get("archived", False),
        "created_at": r["created_at"][:10],
        "pushed_at": r["pushed_at"][:10],
        "days_since_push": days_since_push,
        "maintenance_bucket": (
            "Archived" if r.get("archived") else
            "Active (<=30d)" if days_since_push <= 30 else
            "Recent (31-90d)" if days_since_push <= 90 else
            "Stale (91-180d)" if days_since_push <= 180 else
            "Dormant (>180d)"
        ),
        "category": classify(r),
        "description": (r.get("description") or "").replace("\n", " ").strip()[:220],
        "verified_date": "2026-12-16",
    })

# Security & transport audit on TOP 100 dedicated MCP servers via GitHub API (README + SECURITY.md)
sec_audit = []
for r in rows[:100]:
    fn = r["full_name"]
    readme_obj = gh_api(f"repos/{fn}/readme")
    readme_txt = ""
    if readme_obj and readme_obj.get("content"):
        try:
            readme_txt = base64.b64decode(readme_obj["content"]).decode("utf-8", errors="ignore").lower()
        except Exception:
            pass
    has_sec_md = gh_api(f"repos/{fn}/contents/SECURITY.md") is not None
    uses_stdio = bool(re.search(r"\bstdio\b|\"command\"\s*:\s*\"(npx|uvx|node|python|docker)", readme_txt))
    uses_remote_http = bool(re.search(r"streamable.?http|/sse\b|\bsse\b|remote mcp|https?://[^\s\"]+/mcp", readme_txt))
    uses_oauth = bool(re.search(r"\boauth\b|oauth2|oauth 2", readme_txt))
    uses_static_key = bool(re.search(r"api_key|api-key|access_token|bearer |pat_|secret_key|\"env\"\s*:", readme_txt))
    sec_audit.append({
        "full_name": fn,
        "stars": r["stars"],
        "owner_type": r["owner_type"],
        "license": r["license"],
        "has_security_md": has_sec_md,
        "mentions_stdio_local": uses_stdio,
        "mentions_remote_http_sse": uses_remote_http,
        "mentions_oauth": uses_oauth,
        "mentions_static_api_key_or_env": uses_static_key,
    })
    time.sleep(0.08)

(OUT_DIR / "mcp_servers_clean.json").write_text(json.dumps(rows, indent=2))
with open(OUT_DIR / "mcp_servers_clean.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

(OUT_DIR / "top100_security_audit.json").write_text(json.dumps(sec_audit, indent=2))
with open(OUT_DIR / "top100_security_audit.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(sec_audit[0].keys()))
    w.writeheader()
    w.writerows(sec_audit)

summary = {
    "total_dedicated_mcp_servers": len(rows),
    "verified_date": "2026-12-16",
    "owner_type": dict(Counter(r["owner_type"] for r in rows).most_common()),
    "maintenance_bucket": dict(Counter(r["maintenance_bucket"] for r in rows).most_common()),
    "stale_or_dormant_over_90d": sum(1 for r in rows if r["days_since_push"] > 90 or r["archived"]),
    "dormant_over_180d": sum(1 for r in rows if r["days_since_push"] > 180 or r["archived"]),
    "license": dict(Counter(r["license"] for r in rows).most_common(10)),
    "no_license_count": sum(1 for r in rows if r["license"] == "NONE"),
    "language": dict(Counter(r["language"] for r in rows).most_common(10)),
    "category": dict(Counter(r["category"] for r in rows).most_common()),
    "top100_security": {
        "sample_size": len(sec_audit),
        "has_security_md": sum(1 for x in sec_audit if x["has_security_md"]),
        "mentions_stdio_local": sum(1 for x in sec_audit if x["mentions_stdio_local"]),
        "mentions_remote_http_sse": sum(1 for x in sec_audit if x["mentions_remote_http_sse"]),
        "mentions_oauth": sum(1 for x in sec_audit if x["mentions_oauth"]),
        "mentions_static_api_key_or_env": sum(1 for x in sec_audit if x["mentions_static_api_key_or_env"]),
    }
}
(OUT_DIR / "summary_clean.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
