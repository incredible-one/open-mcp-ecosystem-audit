import base64, csv, json, re, subprocess, time, urllib.request, urllib.error, ssl
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter

OUT_DIR = Path("/Users/philip/.gemini/antigravity-cli/brain/ddc33485-adf0-44cd-a02a-526ad4fb2bf9/scratch/research-datasets/study4_mcp")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
ctx = ssl.create_default_context()

def gh_get(url):
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "IncredibleOpenResearch/1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8", errors="ignore"))
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                reset = int(e.headers.get("X-RateLimit-Reset", "0") or 0)
                wait = max(5, min(65, reset - int(time.time()) + 2)) if reset else 15
                print(f"Rate limit {e.code} on {url[:70]} -> sleeping {wait}s", flush=True)
                time.sleep(wait)
                continue
            return e.code, None
        except Exception:
            time.sleep(1.5)
    return 0, None

def gh_search(query, max_pages=10):
    items = []
    q_enc = urllib.parse.quote(query, safe="")
    for p in range(1, max_pages + 1):
        status, data = gh_get(f"https://api.github.com/search/repositories?q={q_enc}&sort=stars&order=desc&per_page=100&page={p}")
        if status != 200 or not data:
            break
        batch = data.get("items", [])
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 100:
            break
        time.sleep(2.1)  # GitHub search rate limit: 30 req/min
    return items

import urllib.parse

# Shard by star bands so we bypass GitHub's 1,000-result cap per search query
QUERIES = [
    ("mcp-server in:name is:public fork:false stars:>=100", 10),
    ("mcp-server in:name is:public fork:false stars:20..99", 10),
    ("mcp-server in:name is:public fork:false stars:8..19", 10),
    ("mcp-server in:name is:public fork:false stars:4..7", 10),
    ("mcp-server in:name is:public fork:false stars:2..3", 10),
    ("mcp in:name server in:description is:public fork:false stars:>=50", 10),
    ("mcp in:name server in:description is:public fork:false stars:15..49", 10),
    ("mcp in:name server in:description is:public fork:false stars:5..14", 10),
    ("topic:mcp-server mcp in:name is:public fork:false stars:>=5", 10),
    ("topic:mcp-server mcp in:name is:public fork:false stars:2..4", 10),
]

EXCLUDE_NAME_PATTERNS = [
    r"awesome", r"sdk$", r"-sdk", r"client", r"inspector", r"gateway", r"proxy",
    r"framework", r"boilerplate", r"template", r"starter", r"tutorial", r"example",
    r"fastmcp", r"mcp-use", r"mcp-hub", r"mcp-manager", r"mcp-cli", r"mcp-bridge",
    r"mcp-agent", r"registry", r"catalog", r"directory", r"marketplace", r"router",
    r"skills", r"prompts", r"benchmarks", r"eval", r"course", r"learn", r"workshop",
    r"demo", r"playground", r"sandbox", r"studio", r"desktop", r"chat", r"ui$", r"-ui"
]

def is_dedicated_mcp_server(r):
    name = r["name"].lower()
    desc = (r.get("description") or "").lower()
    if "mcp" not in name:
        return False
    for pat in EXCLUDE_NAME_PATTERNS:
        if re.search(pat, name):
            return False
    if any(bad in desc for bad in [
        "awesome list", "curated list", "official sdk", "mcp client", "client for mcp",
        "framework for building mcp", "build mcp servers", "mcp host", "mcp inspector",
        "mcp gateway", "mcp registry", "collection of mcp", "list of mcp", "directory of mcp"
    ]):
        return False
    return True

by_id = {}
for q, mp in QUERIES:
    batch = gh_search(q, max_pages=mp)
    added = 0
    for r in batch:
        if is_dedicated_mcp_server(r) and r["id"] not in by_id:
            by_id[r["id"]] = r
            added += 1
    print(f"Query [{q}] -> {len(batch)} raw, +{added} clean (total {len(by_id)})", flush=True)

repos = sorted(by_id.values(), key=lambda x: -x["stargazers_count"])
print(f"Total filtered dedicated MCP server repos: {len(repos)}", flush=True)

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

print(f"Auditing Top-500 repos for SECURITY.md, transport, and auth...", flush=True)

def audit_repo(r):
    fn = r["full_name"]
    st_r, readme_obj = gh_get(f"https://api.github.com/repos/{fn}/readme")
    readme_txt = ""
    if st_r == 200 and readme_obj and readme_obj.get("content"):
        try:
            readme_txt = base64.b64decode(readme_obj["content"]).decode("utf-8", errors="ignore").lower()
        except Exception:
            pass
    st_s1, _ = gh_get(f"https://api.github.com/repos/{fn}/contents/SECURITY.md")
    has_sec_md = (st_s1 == 200)
    if not has_sec_md:
        st_s2, _ = gh_get(f"https://api.github.com/repos/{fn}/contents/.github/SECURITY.md")
        has_sec_md = (st_s2 == 200)

    uses_stdio = bool(re.search(r"\bstdio\b|\"command\"\s*:\s*\"(npx|uvx|node|python|docker)", readme_txt))
    uses_remote_http = bool(re.search(r"streamable.?http|/sse\b|\bsse\b|remote mcp|https?://[^\s\"]+/mcp", readme_txt))
    uses_oauth = bool(re.search(r"\boauth\b|oauth2|oauth 2", readme_txt))
    uses_static_key = bool(re.search(r"api_key|api-key|access_token|bearer |pat_|secret_key|\"env\"\s*:", readme_txt))
    return {
        "full_name": fn,
        "stars": r["stars"],
        "owner_type": r["owner_type"],
        "license": r["license"],
        "has_security_md": has_sec_md,
        "mentions_stdio_local": uses_stdio,
        "mentions_remote_http_sse": uses_remote_http,
        "mentions_oauth": uses_oauth,
        "mentions_static_api_key_or_env": uses_static_key,
    }

top500_targets = rows[:500]
sec_audit = []
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(audit_repo, r): idx for idx, r in enumerate(top500_targets)}
    indexed = []
    done = 0
    for fut in as_completed(futs):
        done += 1
        indexed.append((futs[fut], fut.result()))
        if done % 100 == 0:
            print(f"Top-500 security audit progress: {done}/500", flush=True)
    indexed.sort(key=lambda x: x[0])
    sec_audit = [x[1] for x in indexed]

(OUT_DIR / "mcp_servers_final.json").write_text(json.dumps(rows, indent=2))
with open(OUT_DIR / "mcp_servers_final.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

(OUT_DIR / "top500_security_audit.json").write_text(json.dumps(sec_audit, indent=2))
with open(OUT_DIR / "top500_security_audit.csv", "w", newline="") as f:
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
    "license": dict(Counter(r["license"] for r in rows).most_common(12)),
    "no_license_count": sum(1 for r in rows if r["license"] == "NONE"),
    "language": dict(Counter(r["language"] for r in rows).most_common(12)),
    "category": dict(Counter(r["category"] for r in rows).most_common()),
    "top500_security": {
        "sample_size": len(sec_audit),
        "has_security_md": sum(1 for x in sec_audit if x["has_security_md"]),
        "missing_security_md": sum(1 for x in sec_audit if not x["has_security_md"]),
        "mentions_stdio_local": sum(1 for x in sec_audit if x["mentions_stdio_local"]),
        "mentions_remote_http_sse": sum(1 for x in sec_audit if x["mentions_remote_http_sse"]),
        "mentions_oauth": sum(1 for x in sec_audit if x["mentions_oauth"]),
        "mentions_static_api_key_or_env": sum(1 for x in sec_audit if x["mentions_static_api_key_or_env"]),
    },
    "top100_security": {
        "sample_size": len(sec_audit[:100]),
        "has_security_md": sum(1 for x in sec_audit[:100] if x["has_security_md"]),
        "mentions_oauth": sum(1 for x in sec_audit[:100] if x["mentions_oauth"]),
        "mentions_static_api_key_or_env": sum(1 for x in sec_audit[:100] if x["mentions_static_api_key_or_env"]),
    }
}
(OUT_DIR / "summary_final.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2), flush=True)
