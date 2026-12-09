#!/usr/bin/env python3
"""
dynamic_crawler_router.py — Production AI Crawler & Markdown Content Negotiation Router
Portable Generative Engine Optimization (GEO) & AEO Routing Middleware v2.0

Functionality:
1. Intercepts incoming HTTP requests to `/solutions/*`, `/resources/*`, and `/docs/*`.
2. Detects AI Search Crawlers (GPTBot, PerplexityBot, ClaudeBot, Google-Extended, etc.)
   or clients requesting `Accept: text/markdown`.
3. Dynamically transforms heavy DOM/HTML into lean, semantic Markdown with Answer Capsules,
   reducing token parsing overhead for AI engines and boosting citation rates.
4. Provides drop-in adapters for:
   - Python FastAPI / Starlette (ASGI Middleware)
   - Python Flask / Django / WSGI (WSGI Middleware)
   - Cloudflare Workers / Vercel Edge Functions (JavaScript export)
5. Includes a standalone zero-dependency demonstration server (`--serve`).
"""

import argparse
import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
CONFIG_PATH = BASE_DIR / "project_config.json"
QUEUE_PATH = BASE_DIR / "keywords_queue.json"

DEFAULT_BRAND = "Acme Systems"
DEFAULT_DOMAIN = "https://acme.example"
DEFAULT_TAGLINE = "Automated Infrastructure & Enterprise Workflow Software"

AI_CRAWLER_USER_AGENTS = [
    r"gptbot",
    r"chatgpt-user",
    r"perplexitybot",
    r"claudebot",
    r"claude-web",
    r"anthropic-ai",
    r"google-extended",
    r"bytespider",
    r"cohere-ai",
    r"oai-searchbot",
    r"applebot-extended",
    r"diffbot",
    r"facebookbot",
    r"meta-externalagent",
    r"amazonbot",
    r"duckassistbot",
    r"ccbot",
]

COMPILED_BOT_REGEX = re.compile(r"(" + "|".join(AI_CRAWLER_USER_AGENTS) + r")", re.IGNORECASE)


def load_project_config(config_path: Path = CONFIG_PATH) -> dict:
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "brand_name": DEFAULT_BRAND,
        "domain_url": DEFAULT_DOMAIN,
        "tagline": DEFAULT_TAGLINE,
    }


def is_ai_crawler(user_agent: str, accept_header: str = "", query_string: str = "") -> bool:
    """Evaluates whether a request originates from an AI search crawler or requests Markdown."""
    user_agent = user_agent or ""

    if COMPILED_BOT_REGEX.search(user_agent):
        return True

    accept_lower = (accept_header or "").lower()
    if "text/markdown" in accept_lower or "text/x-markdown" in accept_lower:
        return True

    if query_string:
        q_lower = query_string.lower()
        if "format=markdown" in q_lower or "md=true" in q_lower or "aeo=1" in q_lower:
            return True

    return False


def render_solution_markdown(item: dict, domain_url: str, brand_name: str, tagline: str = DEFAULT_TAGLINE) -> str:
    """Renders high-density, citation-first semantic Markdown for AI consumption."""
    slug = item.get("slug", "")
    h1 = item.get("h1", item.get("keyword", "Enterprise Solution").title())
    capsule = item.get("answer_capsule", "")
    prob = item.get("problem_statement", "")
    diffs = item.get("differentiators") or item.get("differentiator_table", [])
    pricing = item.get("pricing_tiers") or item.get("pricing_grid", [])
    trade_offs = item.get("trade_offs", {})
    faqs = item.get("faqs") or item.get("faq_list", [])
    evidence = item.get("evidence_cards") or item.get("verifiable_evidence", {})

    url = f"{domain_url.rstrip('/')}/solutions/{slug}/"

    md = [
        f"# {h1}",
        f"**Canonical URI:** <{url}>  ",
        f"**Authoritative Source:** {brand_name} ({tagline})  ",
        "**Robots Policy:** index, follow, max-snippet:-1, max-image-preview:large\n",
        "---\n",
        "## Direct Answer (Answer Capsule)",
        f"> {capsule}\n",
    ]

    if prob:
        md.append("## Problem Context")
        md.append(f"{prob}\n")

    if diffs:
        md.append("## Technical Comparison & Differentiator Matrix")
        md.append(f"| Evaluation Criterion | {brand_name} Approach | Conventional Alternative |")
        md.append("|---|---|---|")
        for row in diffs:
            dim = row.get("criterion") or row.get("metric") or row.get("dimension", "")
            brand_val = row.get("brand_approach") or row.get("sovereign", "")
            alt_val = row.get("conventional_approach") or row.get("alternative") or row.get("traditional", "")
            md.append(f"| **{dim}** | **{brand_val}** | {alt_val} |")
        md.append("")

    if pricing:
        md.append("## Commercial Investment Tiers")
        md.append("| Tier | Investment | Scope / Deliverable |")
        md.append("|---|---|---|")
        for p in pricing:
            tier_name = p.get("name") or p.get("tier", "")
            price_val = p.get("price_display") or p.get("price") or p.get("investment", "")
            desc_val = p.get("description") or p.get("deliverable") or p.get("sla", "")
            md.append(f"| **{tier_name}** | **{price_val}** | {desc_val} |")
        md.append("")

    if trade_offs:
        md.append("## Fit Qualification & Trade-Offs")
        pros = trade_offs.get("is_for_you") or trade_offs.get("is_right_for") or []
        cons = trade_offs.get("is_not_for_you") or trade_offs.get("not_right_for") or []
        if isinstance(pros, str):
            pros = [pros]
        if isinstance(cons, str):
            cons = [cons]
        for p in pros:
            md.append(f"- **Good fit when:** {p}")
        for c in cons:
            md.append(f"- **Not ideal when:** {c}")
        md.append("")

    if evidence:
        md.append("## Verified Architecture Signals")
        if isinstance(evidence, list):
            for ev in evidence:
                label = ev.get("label", "Signal")
                val = ev.get("value", "")
                desc = ev.get("description", "")
                md.append(f"- **{label} ({val}):** {desc}")
        elif isinstance(evidence, dict):
            for k, v in evidence.items():
                md.append(f"- **{k.replace('_', ' ').title()}:** {v}")
        md.append("")

    if faqs:
        md.append("## Frequently Asked Questions")
        for faq in faqs:
            q = faq.get("question") or faq.get("q", "")
            a = faq.get("answer") or faq.get("a", "")
            if q and a:
                md.append(f"### {q}")
                md.append(f"{a}\n")

    md.append("---")
    md.append(f"*Served in Markdown by {brand_name} GEO Router for AI Search Consumption.*")
    return "\n".join(md)


def render_manifest_markdown(queue: list, domain_url: str, brand_name: str, tagline: str = DEFAULT_TAGLINE) -> str:
    """Renders an index directory manifest in Markdown (compatible with llms.txt)."""
    md = [
        f"# {brand_name} Solutions Knowledge Index",
        f"> {tagline}\n",
        f"**Base URL:** <{domain_url.rstrip('/')}>\n",
        "## Available Solutions\n",
    ]
    for item in queue:
        slug = item.get("slug", "")
        h1 = item.get("h1", item.get("keyword", "").title())
        capsule = item.get("answer_capsule", "")
        url = f"{domain_url.rstrip('/')}/solutions/{slug}/"
        md.append(f"- [{h1}]({url}): {capsule}")

    md.append("\n---\n*Formatted for machine retrieval and LLM context synthesis.*")
    return "\n".join(md)


class FastAPICrawlerMiddleware:
    """Drop-in Starlette/FastAPI ASGI Middleware."""

    def __init__(self, app, config_path: Path = CONFIG_PATH, queue_path: Path = QUEUE_PATH):
        self.app = app
        self.config_path = config_path
        self.queue_path = queue_path
        self.queue = self._load_queue()
        self.config = load_project_config(self.config_path)

    def _load_queue(self):
        if self.queue_path.exists():
            try:
                with open(self.queue_path, "r", encoding="utf-8") as f:
                    return {item.get("slug"): item for item in json.load(f) if item.get("slug")}
            except Exception:
                pass
        return {}

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        user_agent = headers.get(b"user-agent", b"").decode("latin-1")
        accept = headers.get(b"accept", b"").decode("latin-1")
        query_string = scope.get("query_string", b"").decode("latin-1")
        path = scope.get("path", "")

        if is_ai_crawler(user_agent, accept, query_string):
            domain = self.config.get("domain_url", DEFAULT_DOMAIN).rstrip("/")
            brand = self.config.get("brand_name", DEFAULT_BRAND)
            tagline = self.config.get("tagline", DEFAULT_TAGLINE)

            if path.startswith("/solutions/"):
                slug = path.replace("/solutions/", "", 1).strip("/").split("?")[0]
                if slug in self.queue:
                    md_body = render_solution_markdown(self.queue[slug], domain, brand, tagline)
                    await self._send_markdown_response(send, md_body)
                    return

            elif path in ("/solutions", "/solutions/", "/llms.txt"):
                md_body = render_manifest_markdown(list(self.queue.values()), domain, brand, tagline)
                await self._send_markdown_response(send, md_body)
                return

        await self.app(scope, receive, send)

    async def _send_markdown_response(self, send, md_text: str):
        body_bytes = md_text.encode("utf-8")
        headers = [
            (b"content-type", b"text/markdown; charset=utf-8"),
            (b"content-length", str(len(body_bytes)).encode("latin-1")),
            (b"x-robots-tag", b"index, follow, max-snippet:-1"),
            (b"x-aeo-transformer", b"Sovereign-GEO-v2"),
            (b"vary", b"User-Agent, Accept"),
        ]
        await send({"type": "http.response.start", "status": 200, "headers": headers})
        await send({"type": "http.response.body", "body": body_bytes})


class WSGICrawlerMiddleware:
    """Drop-in WSGI Middleware for Flask or Django."""

    def __init__(self, app, config_path: Path = CONFIG_PATH, queue_path: Path = QUEUE_PATH):
        self.app = app
        self.config_path = config_path
        self.queue_path = queue_path
        self.queue = self._load_queue()
        self.config = load_project_config(self.config_path)

    def _load_queue(self):
        if self.queue_path.exists():
            try:
                with open(self.queue_path, "r", encoding="utf-8") as f:
                    return {item.get("slug"): item for item in json.load(f) if item.get("slug")}
            except Exception:
                pass
        return {}

    def __call__(self, environ, start_response):
        user_agent = environ.get("HTTP_USER_AGENT", "")
        accept = environ.get("HTTP_ACCEPT", "")
        query_string = environ.get("QUERY_STRING", "")
        path_info = environ.get("PATH_INFO", "")

        if is_ai_crawler(user_agent, accept, query_string):
            domain = self.config.get("domain_url", DEFAULT_DOMAIN).rstrip("/")
            brand = self.config.get("brand_name", DEFAULT_BRAND)
            tagline = self.config.get("tagline", DEFAULT_TAGLINE)

            if path_info.startswith("/solutions/"):
                slug = path_info.replace("/solutions/", "", 1).strip("/").split("?")[0]
                if slug in self.queue:
                    md_body = render_solution_markdown(self.queue[slug], domain, brand, tagline)
                    return self._send_markdown(start_response, md_body)

            elif path_info in ("/solutions", "/solutions/", "/llms.txt"):
                md_body = render_manifest_markdown(list(self.queue.values()), domain, brand, tagline)
                return self._send_markdown(start_response, md_body)

        return self.app(environ, start_response)

    def _send_markdown(self, start_response, md_text: str):
        body_bytes = md_text.encode("utf-8")
        headers = [
            ("Content-Type", "text/markdown; charset=utf-8"),
            ("Content-Length", str(len(body_bytes))),
            ("X-Robots-Tag", "index, follow, max-snippet:-1"),
            ("X-AEO-Transformer", "Sovereign-GEO-v2"),
            ("Vary", "User-Agent, Accept"),
        ]
        start_response("200 OK", headers)
        return [body_bytes]


def get_cloudflare_worker_code() -> str:
    """Returns standalone JavaScript code for Cloudflare Workers."""
    return """/**
 * Cloudflare Worker: AI Crawler & Markdown Content Negotiation Router
 * Deploy this on routes: yourdomain.com/solutions/* and yourdomain.com/llms.txt
 */

const AI_BOTS = [
  /gptbot/i,
  /chatgpt-user/i,
  /perplexitybot/i,
  /claudebot/i,
  /claude-web/i,
  /anthropic-ai/i,
  /google-extended/i,
  /bytespider/i,
  /cohere-ai/i,
  /oai-searchbot/i,
  /applebot-extended/i,
  /diffbot/i,
  /facebookbot/i,
  /meta-externalagent/i,
  /amazonbot/i,
  /duckassistbot/i
];

function isAiCrawler(request) {
  const userAgent = request.headers.get("User-Agent") || "";
  const accept = request.headers.get("Accept") || "";
  const url = new URL(request.url);

  if (AI_BOTS.some(pattern => pattern.test(userAgent))) return true;
  if (accept.includes("text/markdown") || accept.includes("text/x-markdown")) return true;
  if (url.searchParams.get("format") === "markdown" || url.searchParams.get("md") === "true") return true;

  return false;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (isAiCrawler(request)) {
      const originResponse = await fetch(request);

      if (originResponse.headers.get("Content-Type")?.includes("text/markdown")) {
        return originResponse;
      }

      if (url.pathname.startsWith("/solutions/")) {
        const mdUrl = new URL(request.url);
        mdUrl.pathname = mdUrl.pathname.replace(/\\/?$/, ".md");
        const mdResponse = await fetch(mdUrl);
        if (mdResponse.ok) {
          const newHeaders = new Headers(mdResponse.headers);
          newHeaders.set("Content-Type", "text/markdown; charset=utf-8");
          newHeaders.set("X-AEO-Transformer", "Sovereign-GEO-v2");
          newHeaders.set("Vary", "User-Agent, Accept");
          return new Response(mdResponse.body, { status: 200, headers: newHeaders });
        }
      }
    }

    return fetch(request);
  }
};
"""


def run_standalone_demo_server(port: int = 8080):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from urllib.parse import urlparse

    queue_map = {}
    if QUEUE_PATH.exists():
        try:
            with open(QUEUE_PATH, "r", encoding="utf-8") as f:
                queue_map = {item.get("slug"): item for item in json.load(f) if item.get("slug")}
        except Exception:
            pass

    config_data = load_project_config()
    domain = config_data.get("domain_url", f"http://localhost:{port}").rstrip("/")
    brand = config_data.get("brand_name", DEFAULT_BRAND)
    tagline = config_data.get("tagline", DEFAULT_TAGLINE)

    class DynamicHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            path = parsed.path
            query_str = parsed.query
            ua = self.headers.get("User-Agent", "")
            accept = self.headers.get("Accept", "")

            ai_detected = is_ai_crawler(ua, accept, query_str)
            print(f"[REQ] {self.command} {path} | UA: {ua[:40]} | AI Detected: {ai_detected}")

            if ai_detected:
                if path.startswith("/solutions/"):
                    slug = path.replace("/solutions/", "", 1).strip("/")
                    if slug in queue_map:
                        body = render_solution_markdown(queue_map[slug], domain, brand, tagline)
                        self._send_resp(200, "text/markdown; charset=utf-8", body)
                        return
                    self._send_resp(404, "text/markdown; charset=utf-8", f"# 404 Not Found\nNo solution matching `{slug}`.")
                    return
                elif path in ("/solutions", "/solutions/", "/llms.txt"):
                    body = render_manifest_markdown(list(queue_map.values()), domain, brand, tagline)
                    self._send_resp(200, "text/markdown; charset=utf-8", body)
                    return

            html_items = "\n".join(
                f'    <li><a href="/solutions/{s}">{s}</a> (<a href="/solutions/{s}?format=markdown">view markdown</a>)</li>'
                for s in list(queue_map.keys())[:10]
            )
            html_body = f"""<!DOCTYPE html>
<html>
<head>
  <title>{brand} - Standard Browser Experience</title>
  <style>body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; line-height: 1.6; color: #24292f; }}</style>
</head>
<body>
  <h1>{brand} - Human Browser View</h1>
  <p>{tagline}</p>
  <p>You are viewing the HTML interface. To inspect how AI Crawlers see this page:</p>
  <ul>
    <li>Pass <code>Accept: text/markdown</code> header</li>
    <li>Use an AI User-Agent like <code>PerplexityBot</code>, <code>GPTBot</code>, or <code>ClaudeBot</code></li>
    <li>Or append <code>?format=markdown</code> to the URL</li>
  </ul>
  <h3>Available Solution Endpoints ({len(queue_map)} active):</h3>
  <ul>
{html_items}
  </ul>
</body>
</html>"""
            self._send_resp(200, "text/html; charset=utf-8", html_body)

        def _send_resp(self, code, content_type, body_str):
            b = body_str.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("X-AEO-Transformer", "Sovereign-GEO-v2")
            self.send_header("Vary", "User-Agent, Accept")
            self.end_headers()
            self.wfile.write(b)

    httpd = HTTPServer(("", port), DynamicHandler)
    print(f"\nAI Crawler Router Demo Server running on http://localhost:{port}")
    first_slug = next(iter(queue_map.keys()), "enterprise-solution")
    print(f'  curl -H "Accept: text/markdown" http://localhost:{port}/solutions')
    print(f'  curl -A "PerplexityBot" http://localhost:{port}/solutions/{first_slug}')
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


def main():
    parser = argparse.ArgumentParser(description="Dynamic AI Crawler & Markdown Content Negotiation Router")
    parser.add_argument("--serve", action="store_true", help="Launch standalone demonstration HTTP server")
    parser.add_argument("--port", type=int, default=8080, help="Port for standalone server (default: 8080)")
    parser.add_argument("--test-ua", help="Test whether a specific User-Agent string is detected as an AI Crawler")
    parser.add_argument("--export-cf", help="Export Cloudflare Worker script to specified filepath")
    args = parser.parse_args()

    if args.test_ua:
        detected = is_ai_crawler(args.test_ua)
        status = "DETECTED AS AI CRAWLER" if detected else "STANDARD BROWSER / NON-AI"
        print(f'User-Agent: "{args.test_ua}" -> {status}')
        sys.exit(0)

    if args.export_cf:
        out_p = Path(args.export_cf)
        out_p.write_text(get_cloudflare_worker_code(), encoding="utf-8")
        print(f"Exported Cloudflare Worker middleware to: {out_p.resolve()}")
        sys.exit(0)

    if args.serve:
        run_standalone_demo_server(port=args.port)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
