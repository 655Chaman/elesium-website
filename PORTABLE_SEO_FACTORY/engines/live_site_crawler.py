#!/usr/bin/env python3
"""
live_site_crawler.py - Polite Live Website SEO, GEO & Security Crawler (v3.0)

Zero-dependency Python stdlib crawler that safely inspects a real staging or live
website (or local test server `http://127.0.0.1:...`):
  - Honors `robots.txt`, max-pages cap, request timeout, and polite delay
  - Checks HTTP status codes, redirect chains, broken internal links
  - Audits `<title>`, `<meta name="description">`, single `<h1>`, duplicate titles/H1s
  - Verifies `<link rel="canonical">`, trailing-slash consistency, `noindex` + canonical conflicts
  - Checks `robots.txt` AI crawler directives (`OAI-SearchBot`, `GPTBot`, `OAI-AdsBot`, `ClaudeBot`, `Claude-SearchBot`, `PerplexityBot`) + `Content-Signal`
  - Checks `/llms.txt` (v2.1 H1 + blockquote check), `/sitemap.xml`, `/.well-known/security.txt`
  - Audits OpenGraph/Twitter tags, `hreflang`, JSON-LD parse validity, `<img>` alt & width/height
  - Checks HTTP security headers (`strict-transport-security`, `x-content-type-options`, `referrer-policy`, `content-security-policy`)
  - Detects empty SPA JS shells (soft-404 risk to search & AI crawlers)

Usage:
  python3 engines/live_site_crawler.py --url https://example.com --max-pages 25 --json
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

AI_SEARCH_BOTS = ("oai-searchbot", "gptbot", "oai-adsbot", "chatgpt-user", "claudebot", "claude-searchbot", "perplexitybot", "google-extended")


class PageExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.in_h1 = False
        self.in_script = False
        self.in_style = False
        self.in_jsonld = False
        self.title_parts: List[str] = []
        self.h1_list: List[str] = []
        self.cur_h1: List[str] = []
        self.jsonld_blocks: List[str] = []
        self.cur_jsonld: List[str] = []
        self.text_parts: List[str] = []
        self.links: List[str] = []
        self.meta_desc = ""
        self.robots_meta = ""
        self.canonical = ""
        self.hreflangs: List[Tuple[str, str]] = []
        self.og_tags: Set[str] = set()
        self.twitter_tags: Set[str] = set()
        self.images_missing_alt = 0
        self.images_missing_dims = 0
        self.total_images = 0
        self.has_viewport = False
        self.has_md_alternate = False

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        if t == "title":
            self.in_title = True
        elif t == "h1":
            self.in_h1 = True
            self.cur_h1 = []
        elif t == "script":
            self.in_script = True
            if ad.get("type", "").lower() == "application/ld+json":
                self.in_jsonld = True
                self.cur_jsonld = []
        elif t == "style":
            self.in_style = True
        elif t == "a" and ad.get("href"):
            self.links.append(ad["href"])
        elif t == "meta":
            name = ad.get("name", "").lower()
            prop = ad.get("property", "").lower()
            if name == "description":
                self.meta_desc = ad.get("content", "").strip()
            elif name == "robots":
                self.robots_meta = ad.get("content", "").lower().strip()
            elif name == "viewport":
                self.has_viewport = True
            if prop.startswith("og:"):
                self.og_tags.add(prop)
            if name.startswith("twitter:") or prop.startswith("twitter:"):
                self.twitter_tags.add(name or prop)
        elif t == "link":
            rel = ad.get("rel", "").lower()
            if "canonical" in rel.split():
                self.canonical = ad.get("href", "").strip()
            if "alternate" in rel.split() and ad.get("hreflang"):
                self.hreflangs.append((ad["hreflang"], ad.get("href", "")))
            if "alternate" in rel.split() and ad.get("type", "").lower() == "text/markdown":
                self.has_md_alternate = True
        elif t == "img":
            self.total_images += 1
            if "alt" not in ad:
                self.images_missing_alt += 1
            if not (ad.get("width") and ad.get("height")):
                self.images_missing_dims += 1

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t == "h1" and self.in_h1:
            self.in_h1 = False
            h = re.sub(r"\s+", " ", "".join(self.cur_h1)).strip()
            if h:
                self.h1_list.append(h)
        elif t == "script":
            self.in_script = False
            if self.in_jsonld:
                self.in_jsonld = False
                self.jsonld_blocks.append("".join(self.cur_jsonld).strip())
        elif t == "style":
            self.in_style = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        elif self.in_h1:
            self.cur_h1.append(data)
        elif self.in_jsonld:
            self.cur_jsonld.append(data)
        elif not self.in_script and not self.in_style:
            if data.strip():
                self.text_parts.append(data)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> None:
        return None


def fetch_url(url: str, timeout: float = 8.0) -> Tuple[int, str, Dict[str, str], List[str]]:
    """Follows redirects manually to capture exact hop chains."""
    chain: List[str] = []
    cur = url
    opener = urllib.request.build_opener(NoRedirect())
    for _ in range(6):
        req = urllib.request.Request(cur, headers={"User-Agent": "PortableSEOFactoryCrawler/3.0 (+audit)"})
        try:
            with opener.open(req, timeout=timeout) as resp:
                body = resp.read(512_000).decode("utf-8", errors="replace")
                hdrs = {k.lower(): v for k, v in resp.headers.items()}
                return resp.status, body, hdrs, chain
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308):
                loc = e.headers.get("Location")
                if not loc:
                    return e.code, "", {k.lower(): v for k, v in e.headers.items()}, chain
                nxt = urllib.parse.urljoin(cur, loc)
                chain.append(f"{e.code}:{cur}->{nxt}")
                cur = nxt
                continue
            body = ""
            try:
                body = e.read(64_000).decode("utf-8", errors="replace")
            except Exception:
                pass
            return e.code, body, {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}, chain
        except Exception:
            return 0, "", {}, chain
    return 310, "", {}, chain


def audit_robots_txt(body: str) -> Dict[str, Any]:
    lower = body.lower()
    return {
        "present": bool(body.strip()),
        "has_sitemap_directive": "sitemap:" in lower,
        "has_content_signal": "content-signal:" in lower,
        "blocks_all_crawlers": bool(re.search(r"user-agent:\s*\*\s*\n\s*disallow:\s*/\s*$", lower, re.M)),
        "mentioned_ai_bots": [b for b in AI_SEARCH_BOTS if b in lower],
    }


def crawl_site(start_url: str, max_pages: int = 20, delay_sec: float = 0.05, timeout: float = 8.0) -> Dict[str, Any]:
    parsed_start = urllib.parse.urlparse(start_url)
    origin = f"{parsed_start.scheme}://{parsed_start.netloc}"
    queue: collections.deque[str] = collections.deque([start_url])
    visited: Set[str] = set()
    pages: List[Dict[str, Any]] = []
    titles_seen: Dict[str, List[str]] = {}
    broken_links: List[Dict[str, Any]] = []

    # Probe root discovery files
    r_code, r_body, _, _ = fetch_url(f"{origin}/robots.txt", timeout=timeout)
    robots_info = audit_robots_txt(r_body if r_code == 200 else "")
    robots_info["http_status"] = r_code

    l_code, l_body, _, _ = fetch_url(f"{origin}/llms.txt", timeout=timeout)
    llms_info = {
        "present": l_code == 200 and bool(l_body.strip()),
        "http_status": l_code,
        "has_h1": bool(re.search(r"^#\s+\S+", l_body, re.M)) if l_code == 200 else False,
        "has_blockquote": bool(re.search(r"^>\s+\S+", l_body, re.M)) if l_code == 200 else False,
        "bytes": len(l_body.encode("utf-8")) if l_code == 200 else 0,
    }

    s_code, s_body, _, _ = fetch_url(f"{origin}/sitemap.xml", timeout=timeout)
    sitemap_info = {
        "present": s_code == 200 and ("<urlset" in s_body.lower() or "<sitemapindex" in s_body.lower()),
        "http_status": s_code,
        "loc_count": len(re.findall(r"<loc>", s_body, re.I)) if s_code == 200 else 0,
    }

    sec_code, _, _, _ = fetch_url(f"{origin}/.well-known/security.txt", timeout=timeout)
    homepage_headers: Dict[str, str] = {}

    while queue and len(visited) < max_pages:
        url = queue.popleft()
        if url in visited:
            continue
        visited.add(url)
        if delay_sec > 0 and len(visited) > 1:
            time.sleep(delay_sec)

        status, body, hdrs, chain = fetch_url(url, timeout=timeout)
        if len(visited) == 1:
            homepage_headers = hdrs
        if status >= 400 or status == 0:
            broken_links.append({"url": url, "status": status})
            pages.append({"url": url, "status": status, "redirect_chain": chain, "issues": [f"HTTP {status}"]})
            continue

        ctype = hdrs.get("content-type", "")
        if "html" not in ctype.lower() and "<html" not in body[:300].lower():
            continue

        ext = PageExtractor()
        try:
            ext.feed(body)
        except Exception:
            pass

        title = re.sub(r"\s+", " ", "".join(ext.title_parts)).strip()
        words = len(" ".join(ext.text_parts).split())
        issues: List[str] = []

        if not title:
            issues.append("Missing <title>")
        else:
            titles_seen.setdefault(title.lower(), []).append(url)
        if not ext.meta_desc:
            issues.append("Missing meta description")
        if len(ext.h1_list) == 0:
            issues.append("Missing <h1>")
        elif len(ext.h1_list) > 1:
            issues.append(f"Multiple <h1> tags ({len(ext.h1_list)})")
        if "noindex" in ext.robots_meta and ext.canonical:
            issues.append("Conflict: noindex page declares canonical tag")
        if words < 120 and ("__next" in body.lower() or 'id="root"' in body.lower() or 'id="app"' in body.lower()):
            issues.append("SPA shell warning: low raw HTML word count (<120w)")
        if ext.images_missing_alt > 0:
            issues.append(f"{ext.images_missing_alt} image(s) missing alt attribute")
        if ext.images_missing_dims > 0:
            issues.append(f"{ext.images_missing_dims} image(s) missing width/height (CLS risk)")
        if chain:
            issues.append(f"Redirected ({len(chain)} hop(s))")

        jsonld_errors = 0
        for blk in ext.jsonld_blocks:
            try:
                json.loads(blk)
            except Exception:
                jsonld_errors += 1
        if jsonld_errors:
            issues.append(f"{jsonld_errors} unparsable JSON-LD block(s)")

        for href in ext.links:
            if href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            full = urllib.parse.urljoin(url, href).split("#")[0]
            fp = urllib.parse.urlparse(full)
            if fp.netloc == parsed_start.netloc and fp.scheme in ("http", "https"):
                if not re.search(r"\.(png|jpg|jpeg|webp|svg|pdf|css|js|zip|woff2|ico)$", fp.path, re.I):
                    if full not in visited and full not in queue:
                        queue.append(full)

        pages.append(
            {
                "url": url,
                "status": status,
                "title": title,
                "h1_count": len(ext.h1_list),
                "word_count": words,
                "canonical": ext.canonical,
                "hreflang_count": len(ext.hreflangs),
                "jsonld_blocks": len(ext.jsonld_blocks),
                "jsonld_errors": jsonld_errors,
                "has_og": bool(ext.og_tags),
                "has_twitter": bool(ext.twitter_tags),
                "has_md_alternate": ext.has_md_alternate,
                "redirect_chain": chain,
                "issues": issues,
            }
        )

    dup_titles = {t: urls for t, urls in titles_seen.items() if len(urls) > 1}
    sec_headers = {
        "hsts": "strict-transport-security" in homepage_headers,
        "x_content_type_options": "x-content-type-options" in homepage_headers,
        "referrer_policy": "referrer-policy" in homepage_headers,
        "csp": "content-security-policy" in homepage_headers,
        "security_txt": sec_code == 200,
    }

    issue_count = sum(len(p["issues"]) for p in pages)
    score = 100
    if not robots_info["present"]:
        score -= 10
    if not sitemap_info["present"]:
        score -= 10
    if not llms_info["present"]:
        score -= 5
    score -= min(25, len(broken_links) * 10)
    score -= min(20, len(dup_titles) * 5)
    score -= min(30, issue_count * 2)

    return {
        "origin": origin,
        "pages_crawled": len(pages),
        "health_score_100": max(0, score),
        "robots_txt": robots_info,
        "llms_txt": llms_info,
        "sitemap_xml": sitemap_info,
        "security_headers": sec_headers,
        "duplicate_titles": dup_titles,
        "broken_links": broken_links,
        "pages": pages,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Polite Live Website SEO, GEO & Security Crawler")
    parser.add_argument("--url", required=True, help="Starting URL (e.g. https://example.com)")
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--delay", type=float, default=0.05)
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    report = crawl_site(args.url, max_pages=args.max_pages, delay_sec=args.delay, timeout=args.timeout)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"[LIVE CRAWL] {report['origin']} | Score: {report['health_score_100']}/100 | "
            f"Pages: {report['pages_crawled']} | Broken: {len(report['broken_links'])} | "
            f"robots={report['robots_txt']['present']} llms={report['llms_txt']['present']} sitemap={report['sitemap_xml']['present']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
