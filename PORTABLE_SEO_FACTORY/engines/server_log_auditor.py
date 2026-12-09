#!/usr/bin/env python3
"""Server Log Auditor & Crawl Budget Efficiency Engine (Growth Scale / Charles Taylor).

Ingests Apache / Nginx Combined Log Format or Cloudflare JSON-lines access logs to:
1. Classify traffic into Googlebot, AI Search Crawlers (GPTBot, PerplexityBot,
   ClaudeBot, etc.), other search bots, and human visitors.
2. Quantify 301/302/307/308 redirect waste and 404/410/5xx error waste.
3. Detect query-string crawl traps (?utm_, ?filter=, ?sort=, ?page=, faceted loops).
4. Compute the Crawl Budget Efficiency Index: E_crawl = (N_200 / N_googlebot) * 100%.
5. Generate brand-agnostic Nginx disallow / edge directives and robots.txt rules.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qs, urlparse

COMBINED_LOG_REGEX = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+(?P<user>\S+)\s+\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+(?P<protocol>[^"]+)"\s+'
    r'(?P<status>\d{3})\s+(?P<bytes>\S+)\s+"(?P<referrer>[^"]*)"\s+"(?P<user_agent>[^"]*)"'
)

GOOGLEBOT_SIGNATURES: Tuple[str, ...] = (
    "googlebot",
    "googlebot-image",
    "googlebot-video",
    "storebot-google",
    "google-inspectiontool",
    "adsbot-google",
    "apis-google",
)

AI_CRAWLER_SIGNATURES: Tuple[str, ...] = (
    "gptbot",
    "oai-searchbot",
    "chatgpt-user",
    "perplexitybot",
    "perplexity-user",
    "claudebot",
    "claude-web",
    "anthropic-ai",
    "bytespider",
    "ccbot",
    "applebot-extended",
    "google-extended",
    "meta-externalagent",
)

OTHER_BOT_SIGNATURES: Tuple[str, ...] = (
    "bingbot",
    "yandex",
    "duckduckbot",
    "baiduspider",
    "semrushbot",
    "ahrefsbot",
    "mj12bot",
    "dotbot",
)

TRAP_PARAM_TOKENS: Tuple[str, ...] = (
    "utm_",
    "filter=",
    "sort=",
    "order=",
    "page=",
    "page_size=",
    "session_id=",
    "sid=",
    "fbclid=",
    "gclid=",
    "replytocom=",
)


def classify_user_agent(user_agent: str) -> Tuple[str, str]:
    """Returns (bucket, matched_signature) for a User-Agent string."""
    ua_lower = user_agent.lower()
    for sig in GOOGLEBOT_SIGNATURES:
        if sig in ua_lower:
            return "googlebot", sig
    for sig in AI_CRAWLER_SIGNATURES:
        if sig in ua_lower:
            return "ai_crawler", sig
    for sig in OTHER_BOT_SIGNATURES:
        if sig in ua_lower:
            return "other_bot", sig
    return "human", ""


def extract_silo_prefix(path: str) -> str:
    """Extracts a normalized top-level route silo from any URL path."""
    parsed = urlparse(path)
    clean_path = parsed.path or "/"
    if clean_path in ("/", "/index.html"):
        return "/"
    parts = [p for p in clean_path.split("/") if p]
    if not parts:
        return "/"
    return f"/{parts[0]}/"


class ServerLogAuditor:
    """Parses web server / CDN access logs and computes crawl efficiency telemetry."""

    def __init__(self) -> None:
        self.total_lines = 0
        self.unparsed_lines = 0
        self.googlebot_hits = 0
        self.ai_crawler_hits = 0
        self.other_bot_hits = 0
        self.human_hits = 0

        self.status_distribution: Dict[int, int] = defaultdict(int)
        self.googlebot_status: Dict[int, int] = defaultdict(int)
        self.ai_crawler_breakdown: Dict[str, int] = defaultdict(int)
        self.crawl_paths: Dict[str, int] = defaultdict(int)
        self.silo_distribution: Dict[str, int] = defaultdict(int)

        self.redirect_waste_paths: Counter[Tuple[str, int]] = Counter()
        self.error_waste_paths: Counter[Tuple[str, int]] = Counter()
        self.crawler_trap_paths: Counter[Tuple[str, int]] = Counter()
        self.observed_trap_params: Counter[str] = Counter()

    def parse_log_line(self, line: str) -> bool:
        """Parses a single Combined Log Format or Cloudflare JSON log line."""
        stripped = line.strip()
        if not stripped:
            return False

        status: int
        path: str
        ua: str

        if stripped.startswith("{"):
            try:
                obj = json.loads(stripped)
                status = int(obj.get("EdgeResponseStatus") or obj.get("status") or 0)
                path = str(obj.get("ClientRequestURI") or obj.get("path") or "/")
                ua = str(obj.get("ClientRequestUserAgent") or obj.get("user_agent") or "")
            except (ValueError, TypeError):
                self.unparsed_lines += 1
                return False
        else:
            match = COMBINED_LOG_REGEX.match(stripped)
            if not match:
                self.unparsed_lines += 1
                return False
            data = match.groupdict()
            status = int(data["status"])
            path = data["path"]
            ua = data["user_agent"]

        self.total_lines += 1
        self.status_distribution[status] += 1
        bucket, sig = classify_user_agent(ua)

        if bucket == "googlebot":
            self.googlebot_hits += 1
            self.googlebot_status[status] += 1
            self.crawl_paths[path] += 1
            self.silo_distribution[extract_silo_prefix(path)] += 1

            if status in (301, 302, 307, 308):
                self.redirect_waste_paths[(path, status)] += 1
            elif status in (404, 410, 500, 502, 503, 504):
                self.error_waste_paths[(path, status)] += 1

            if "?" in path or any(tok in path.lower() for tok in TRAP_PARAM_TOKENS):
                self.crawler_trap_paths[(path, status)] += 1
                query = urlparse(path).query
                for param in parse_qs(query, keep_blank_values=True):
                    self.observed_trap_params[param] += 1

        elif bucket == "ai_crawler":
            self.ai_crawler_hits += 1
            self.ai_crawler_breakdown[sig] += 1
        elif bucket == "other_bot":
            self.other_bot_hits += 1
        else:
            self.human_hits += 1

        return True

    def parse_file(self, log_path: Path) -> None:
        with log_path.open("r", encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                self.parse_log_line(line)

    def generate_nginx_directives(self) -> str:
        """Generates brand-agnostic Nginx disallow and 410 edge directives."""
        lines = [
            "# ===========================================================================",
            "# PORTABLE NGINX CRAWL-BUDGET PROTECTION & BOT-WASTE DIRECTIVES",
            f"# Generated: {datetime.now(timezone.utc).isoformat()}",
            "# ===========================================================================",
            "",
            "# 1. Discourage indexing on query-string crawl traps",
        ]

        trap_keys = sorted(
            set(self.observed_trap_params.keys())
            | {"utm_source", "utm_medium", "utm_campaign", "filter", "sort", "session_id"}
        )
        regex_alternation = "|".join(re.escape(k) for k in trap_keys)
        lines.extend([
            f'if ($args ~* "({regex_alternation})=") {{',
            '    add_header X-Robots-Tag "noindex, follow, noarchive" always;',
            "}",
            "",
            "# 2. Enforce HTTP 410 Gone on repeated 404 Googlebot dead endpoints",
        ])

        dead_404s = sorted(
            {urlparse(p).path for (p, st) in self.error_waste_paths if st == 404}
        )
        if dead_404s:
            for dead_path in dead_404s[:100]:
                lines.append(f"location = {dead_path} {{ return 410; }}")
        else:
            lines.append("# (No recurring 404 endpoints detected in parsed log)")

        lines.extend([
            "",
            "# 3. Recommended robots.txt disallow rules",
            "# User-agent: *",
        ])
        for param in trap_keys:
            lines.append(f"# Disallow: /*?*{param}=")
        return "\n".join(lines) + "\n"

    def generate_audit_report(self) -> Dict[str, Any]:
        """Builds the structured crawl efficiency audit payload."""
        productive_crawls = self.googlebot_status.get(200, 0)
        redirect_wastes = sum(self.googlebot_status.get(s, 0) for s in (301, 302, 307, 308))
        error_wastes = sum(self.googlebot_status.get(s, 0) for s in (404, 410, 500, 502, 503, 504))
        efficiency_index = (
            (productive_crawls / self.googlebot_hits) * 100.0
            if self.googlebot_hits > 0
            else 100.0
        )

        remediation: List[str] = []
        if redirect_wastes > 0:
            remediation.append(
                f"Update internal links targeting {redirect_wastes} 301/302/307/308 responses to point directly to canonical URLs."
            )
        if error_wastes > 0:
            remediation.append(
                f"Audit {error_wastes} Googlebot 404/410/5xx hits; return HTTP 410 Gone for permanently retired routes."
            )
        if self.crawler_trap_paths:
            remediation.append(
                "Apply X-Robots-Tag noindex/follow and robots.txt parameter disallows to observed query-string crawl traps."
            )
        if not remediation:
            remediation.append("Crawl budget profile nominal; continue monitoring 200-status ratio.")

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "total_requests_audited": self.total_lines,
                "unparsed_lines": self.unparsed_lines,
                "googlebot_requests": self.googlebot_hits,
                "ai_search_crawlers": self.ai_crawler_hits,
                "other_bot_requests": self.other_bot_hits,
                "human_visitors": self.human_hits,
                "crawl_efficiency_index_pct": round(efficiency_index, 2),
                "crawl_efficiency_index": f"{efficiency_index:.2f}%",
            },
            "status_distribution": dict(sorted(self.status_distribution.items())),
            "googlebot_status_breakdown": dict(sorted(self.googlebot_status.items())),
            "ai_crawler_breakdown": dict(sorted(self.ai_crawler_breakdown.items())),
            "silo_distribution": dict(
                sorted(self.silo_distribution.items(), key=lambda x: x[1], reverse=True)
            ),
            "redirect_waste": {
                "total_redirect_hops": redirect_wastes,
                "top_flagged_paths": [
                    {"path": p, "status": s, "hits": c}
                    for (p, s), c in self.redirect_waste_paths.most_common(25)
                ],
            },
            "error_waste": {
                "total_error_hits": error_wastes,
                "top_flagged_paths": [
                    {"path": p, "status": s, "hits": c}
                    for (p, s), c in self.error_waste_paths.most_common(25)
                ],
            },
            "query_string_crawl_traps": {
                "total_trap_hits": sum(self.crawler_trap_paths.values()),
                "unique_trap_urls": len(self.crawler_trap_paths),
                "observed_parameters": dict(self.observed_trap_params.most_common(25)),
                "top_flagged_traps": [
                    {"path": p, "status": s, "hits": c}
                    for (p, s), c in self.crawler_trap_paths.most_common(25)
                ],
            },
            "actionable_remediation": remediation,
            "nginx_disallow_snippet": self.generate_nginx_directives(),
        }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apache/Nginx/Cloudflare Server Log Auditor & Crawl Budget Analyzer"
    )
    parser.add_argument("--log", type=str, required=True, help="Path to access.log (or '-' for stdin)")
    parser.add_argument("--output", type=str, default=None, help="Optional JSON report output file")
    parser.add_argument("--nginx-out", type=str, default=None, help="Optional Nginx disallow snippet output file")
    parser.add_argument("--json", action="store_true", help="Print JSON report to stdout")
    args = parser.parse_args(argv)

    auditor = ServerLogAuditor()
    if args.log == "-":
        for line in sys.stdin:
            auditor.parse_log_line(line)
    else:
        log_path = Path(args.log).resolve()
        if not log_path.exists():
            print(f"[-] Log file not found: {log_path}", file=sys.stderr)
            return 2
        auditor.parse_file(log_path)

    report = auditor.generate_audit_report()

    if args.output:
        out_path = Path(args.output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if args.nginx_out:
        nginx_path = Path(args.nginx_out).resolve()
        nginx_path.parent.mkdir(parents=True, exist_ok=True)
        nginx_path.write_text(report["nginx_disallow_snippet"], encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        s = report["summary"]
        print(
            f"[*] Audited {s['total_requests_audited']} lines | "
            f"Googlebot: {s['googlebot_requests']} | AI Crawlers: {s['ai_search_crawlers']} | "
            f"Humans: {s['human_visitors']} | Crawl Efficiency: {s['crawl_efficiency_index']}"
        )
        print(
            f"[*] Redirect Waste: {report['redirect_waste']['total_redirect_hops']} | "
            f"Error Waste: {report['error_waste']['total_error_hits']} | "
            f"Crawl Traps: {report['query_string_crawl_traps']['total_trap_hits']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
