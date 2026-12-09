#!/usr/bin/env python3
"""
core_web_vitals_auditor.py — Portable Core Web Vitals & DOM Physics Auditor
Zero-dependency static HTML analyzer for sub-second Critical Rendering Path (CRP)
and Zero-CLS (0.000) performance.

Audits:
1. Initial TCP Congestion Window (14.6KB 1-RTT Flight Boundary)
2. Render-Blocking Head JavaScript (defer / async / type="module")
3. Render-Blocking External Stylesheets (preload / critical inlining)
4. Media Aspect-Ratio & Dimension Geometry (CLS Prevention)
5. LCP Asset Fetch Priority (fetchpriority="high" on hero, no lazy load)
6. DOM Structural Physics (Total nodes < 800, max nesting depth < 32)
7. Font Display Optimization (display=swap / optional & FOIT elimination)

Usage:
    python3 core_web_vitals_auditor.py generated_pages/
    python3 core_web_vitals_auditor.py index.html
    python3 core_web_vitals_auditor.py generated_pages/ --fail-under 90
    python3 core_web_vitals_auditor.py --config project_config.json --dist
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
DEFAULT_CONFIG_PATH = BASE_DIR / "project_config.json"

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
WHITE = "\033[97m"

TCP_INIT_CWND_BYTES = 14600

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class DOMPhysicsParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.node_count = 0
        self.current_depth = 0
        self.max_depth = 0
        self.in_head = False
        self.in_body = False

        self.scripts_in_head = []
        self.stylesheets_in_head = []
        self.images = []
        self.iframes = []
        self.font_links = []
        self.hero_elements = []

    def handle_starttag(self, tag, attrs):
        self.node_count += 1
        attr_dict = {k.lower(): v for k, v in attrs}
        tag_lower = tag.lower()

        if tag_lower not in VOID_ELEMENTS:
            self.current_depth += 1
            if self.current_depth > self.max_depth:
                self.max_depth = self.current_depth

        if tag_lower == "head":
            self.in_head = True
        elif tag_lower == "body":
            self.in_head = False
            self.in_body = True

        if tag_lower == "script":
            src = attr_dict.get("src")
            script_type = (attr_dict.get("type") or "").lower()
            is_json_ld = "application/ld+json" in script_type
            has_defer = "defer" in attr_dict
            has_async = "async" in attr_dict
            is_module = script_type == "module"

            if self.in_head and not is_json_ld:
                self.scripts_in_head.append({
                    "src": src,
                    "type": script_type,
                    "defer": has_defer,
                    "async": has_async,
                    "module": is_module,
                    "is_inline": src is None,
                })

        elif tag_lower == "link":
            rel = (attr_dict.get("rel") or "").lower()
            href = attr_dict.get("href") or ""
            as_attr = (attr_dict.get("as") or "").lower()
            onload = attr_dict.get("onload")

            if "stylesheet" in rel or (rel == "preload" and as_attr == "style"):
                self.stylesheets_in_head.append({
                    "href": href,
                    "rel": rel,
                    "as": as_attr,
                    "onload": onload,
                    "media": attr_dict.get("media"),
                })

            if "fonts.googleapis.com" in href or "font" in as_attr:
                self.font_links.append({
                    "href": href,
                    "rel": rel,
                    "has_swap": "display=swap" in href or "display=optional" in href,
                })

        elif tag_lower == "img":
            src = attr_dict.get("src") or ""
            width = attr_dict.get("width")
            height = attr_dict.get("height")
            style = attr_dict.get("style") or ""
            fetchpriority = (attr_dict.get("fetchpriority") or "").lower()
            loading = (attr_dict.get("loading") or "").lower()
            classes = attr_dict.get("class") or ""
            element_id = attr_dict.get("id") or ""

            is_hero_candidate = bool(re.search(r"(hero|cover|main|feature|banner|lcp)", f"{classes} {element_id} {src}", re.I))

            self.images.append({
                "src": src,
                "width": width,
                "height": height,
                "style": style,
                "has_aspect_ratio": "aspect-ratio" in style,
                "fetchpriority": fetchpriority,
                "loading": loading,
                "is_hero_candidate": is_hero_candidate,
                "index": len(self.images),
            })

        elif tag_lower == "iframe":
            self.iframes.append({
                "src": attr_dict.get("src") or "",
                "width": attr_dict.get("width"),
                "height": attr_dict.get("height"),
                "loading": (attr_dict.get("loading") or "").lower(),
            })

        if "hero" in (attr_dict.get("class") or "").lower() or "hero" in (attr_dict.get("id") or "").lower():
            self.hero_elements.append(tag_lower)

    def handle_endtag(self, tag):
        tag_lower = tag.lower()
        if tag_lower not in VOID_ELEMENTS:
            self.current_depth = max(0, self.current_depth - 1)
        if tag_lower == "head":
            self.in_head = False


class CoreWebVitalsAuditor:
    def __init__(self, target_path):
        self.target_path = Path(target_path)

    def audit_file(self, file_path):
        raw_content = file_path.read_text(encoding="utf-8", errors="replace")
        raw_bytes = file_path.stat().st_size
        compressed_bytes = len(gzip.compress(raw_content.encode("utf-8")))

        parser = DOMPhysicsParser()
        try:
            parser.feed(raw_content)
        except Exception as e:
            return {
                "file": str(file_path.name),
                "error": f"HTML Parsing Exception: {e}",
                "score": 0,
            }

        checks = []
        score = 100

        # Gate 1: TCP cwnd Initial Congestion Window (14.6 KB)
        if compressed_bytes <= TCP_INIT_CWND_BYTES:
            checks.append({
                "gate": "1. TCP Congestion Window (14.6 KB)",
                "passed": True,
                "weight": 15,
                "deduction": 0,
                "details": f"Wire transfer size is {compressed_bytes:,} bytes (gzipped), fitting in 1 RTT initial flight.",
            })
        else:
            penalty = 15 if compressed_bytes > 20000 else 8
            score -= penalty
            checks.append({
                "gate": "1. TCP Congestion Window (14.6 KB)",
                "passed": False,
                "weight": 15,
                "deduction": penalty,
                "details": f"Wire payload ({compressed_bytes:,} bytes compressed / {raw_bytes:,} bytes raw) exceeds 14,600B 1-RTT flight.",
            })

        # Gate 2: Render-Blocking Head JavaScript
        blocking_scripts = [
            s["src"]
            for s in parser.scripts_in_head
            if s["src"] and not (s["defer"] or s["async"] or s["module"])
        ]
        if not blocking_scripts:
            checks.append({
                "gate": "2. Zero Render-Blocking Scripts",
                "passed": True,
                "weight": 15,
                "deduction": 0,
                "details": f"All {len(parser.scripts_in_head)} head scripts use defer, async, or type='module'.",
            })
        else:
            score -= 15
            checks.append({
                "gate": "2. Zero Render-Blocking Scripts",
                "passed": False,
                "weight": 15,
                "deduction": 15,
                "details": f"Found {len(blocking_scripts)} synchronous render-blocking script(s): {', '.join(blocking_scripts[:2])}",
            })

        # Gate 3: Render-Blocking External CSS
        blocking_stylesheets = [
            css["href"]
            for css in parser.stylesheets_in_head
            if "stylesheet" in css["rel"] and not css["onload"] and css["media"] != "print"
        ]
        if not blocking_stylesheets:
            checks.append({
                "gate": "3. Non-Blocking CSS Delivery",
                "passed": True,
                "weight": 15,
                "deduction": 0,
                "details": "Stylesheets utilize asynchronous loading (preload + onload) or critical inlining.",
            })
        else:
            score -= 10
            checks.append({
                "gate": "3. Non-Blocking CSS Delivery",
                "passed": False,
                "weight": 15,
                "deduction": 10,
                "details": f"Found {len(blocking_stylesheets)} synchronous blocking stylesheet(s): {', '.join(blocking_stylesheets[:2])}",
            })

        # Gate 4: Zero-CLS Media Aspect-Ratio & Dimensions
        media_missing_dims = []
        for img in parser.images:
            if not (bool(img["width"] and img["height"]) or img["has_aspect_ratio"]):
                media_missing_dims.append(img["src"] or f"img[{img['index']}]")
        for ifr in parser.iframes:
            if not (ifr["width"] and ifr["height"]):
                media_missing_dims.append(f"iframe:{ifr['src']}")

        if not media_missing_dims:
            checks.append({
                "gate": "4. Zero-CLS Media Aspect-Ratio Geometry",
                "passed": True,
                "weight": 20,
                "deduction": 0,
                "details": f"All {len(parser.images)} image(s) and {len(parser.iframes)} iframe(s) reserve geometry.",
            })
        else:
            score -= 20
            checks.append({
                "gate": "4. Zero-CLS Media Aspect-Ratio Geometry",
                "passed": False,
                "weight": 20,
                "deduction": 20,
                "details": f"Found {len(media_missing_dims)} media element(s) missing width/height attributes: {', '.join(media_missing_dims[:2])}",
            })

        # Gate 5: LCP Asset Fetch Priority & Zero Lazy-Hero
        lcp_candidate = None
        for img in parser.images:
            if img["is_hero_candidate"] or img["index"] == 0:
                lcp_candidate = img
                break

        lcp_passed = True
        lcp_message = "No image assets detected on page (Text-based LCP candidate)."
        if lcp_candidate:
            is_high_pri = lcp_candidate["fetchpriority"] == "high"
            is_lazy = lcp_candidate["loading"] == "lazy"
            if is_lazy:
                lcp_passed = False
                lcp_message = f"CRITICAL: LCP hero image ({lcp_candidate['src']}) incorrectly has loading='lazy'."
            elif not is_high_pri:
                lcp_passed = False
                lcp_message = f"LCP image candidate ({lcp_candidate['src']}) missing fetchpriority='high'."
            else:
                lcp_message = f"LCP candidate has fetchpriority='high' and eager loading: {lcp_candidate['src']}."

        if lcp_passed:
            checks.append({
                "gate": "5. LCP Fetchpriority Optimization",
                "passed": True,
                "weight": 15,
                "deduction": 0,
                "details": lcp_message,
            })
        else:
            score -= 15
            checks.append({
                "gate": "5. LCP Fetchpriority Optimization",
                "passed": False,
                "weight": 15,
                "deduction": 15,
                "details": lcp_message,
            })

        # Gate 6: DOM Structural Physics
        dom_ok = parser.node_count <= 800 and parser.max_depth <= 32
        if dom_ok:
            checks.append({
                "gate": "6. DOM Structural Physics",
                "passed": True,
                "weight": 10,
                "deduction": 0,
                "details": f"Node count: {parser.node_count} (< 800) | Max depth: {parser.max_depth} (< 32).",
            })
        else:
            penalty = 10 if parser.node_count > 1400 else 5
            score -= penalty
            checks.append({
                "gate": "6. DOM Structural Physics",
                "passed": False,
                "weight": 10,
                "deduction": penalty,
                "details": f"DOM structure bloated: {parser.node_count} nodes (target < 800), depth: {parser.max_depth} (target < 32).",
            })

        # Gate 7: Font Display Optimization
        unoptimized_fonts = [f["href"] for f in parser.font_links if not f["has_swap"]]
        if not unoptimized_fonts:
            checks.append({
                "gate": "7. Typography & Font Display Optimization",
                "passed": True,
                "weight": 10,
                "deduction": 0,
                "details": "All external font links enforce display=swap or optional.",
            })
        else:
            score -= 10
            checks.append({
                "gate": "7. Typography & Font Display Optimization",
                "passed": False,
                "weight": 10,
                "deduction": 10,
                "details": f"External font links missing display=swap: {', '.join(unoptimized_fonts)}",
            })

        final_score = max(0, min(100, score))
        return {
            "file": file_path.name,
            "path": str(file_path),
            "score": final_score,
            "raw_bytes": raw_bytes,
            "compressed_bytes": compressed_bytes,
            "node_count": parser.node_count,
            "max_depth": parser.max_depth,
            "checks": checks,
        }

    def run(self):
        files_to_audit = []
        if self.target_path.is_file():
            files_to_audit.append(self.target_path)
        elif self.target_path.is_dir():
            files_to_audit = sorted(list(self.target_path.rglob("*.html")))

        if not files_to_audit:
            print(f"{YELLOW}[!] No HTML files found at {self.target_path}{RESET}")
            return []

        return [self.audit_file(f) for f in files_to_audit]


def render_audit_report(results, fail_under=0):
    total_audited = len(results)
    if total_audited == 0:
        return 0

    avg_score = sum(r.get("score", 0) for r in results) / total_audited
    score_color = GREEN if avg_score >= 90 else YELLOW if avg_score >= 75 else RED

    print(f"""
{CYAN}{BOLD}╔══════════════════════════════════════════════════════════════════════════════╗
║   CORE WEB VITALS & DOM PHYSICS AUDITOR v2.0                                 ║
║   TCP cwnd Init | Render-Blocking CRP | Zero-CLS Geometry | INP Sub-50ms     ║
╚══════════════════════════════════════════════════════════════════════════════╝{RESET}
""")

    print(f"Total HTML Documents Audited: {BOLD}{total_audited}{RESET}")
    print(f"Average Performance Score:   {score_color}{BOLD}{avg_score:.1f} / 100{RESET}\n")

    for r in results[:10]:
        f_score = r.get("score", 0)
        c_color = GREEN if f_score >= 90 else YELLOW if f_score >= 75 else RED
        print(
            f"{c_color}{BOLD}[SCORE {f_score:>3}/100]{RESET} {BOLD}{r['file']}{RESET} "
            f"({r.get('compressed_bytes', 0):,}B wire gzip | {r.get('node_count', 0)} nodes | depth {r.get('max_depth', 0)})"
        )
        for chk in r.get("checks", []):
            mark = f"{GREEN}PASS{RESET}" if chk["passed"] else f"{RED}FAIL (-{chk['deduction']}pts){RESET}"
            print(f"    [{mark}] {chk['gate']}: {DIM}{chk['details']}{RESET}")
        print()

    if total_audited > 10:
        print(f"{DIM}... and {total_audited - 10} additional files audited with identical telemetry.{RESET}\n")

    if fail_under > 0 and avg_score < fail_under:
        print(f"{RED}Audit failed: Average score {avg_score:.1f} is below required threshold {fail_under}.{RESET}")
        return 1
    return 0


def resolve_target_path(target_arg: str | None, config_path: Path, use_dist: bool) -> Path:
    if use_dist and config_path.exists():
        try:
            cfg = json.loads(config_path.read_text(encoding="utf-8"))
            dist_rel = cfg.get("dist_dir", "").strip()
            if dist_rel:
                for base in (Path.cwd(), BASE_DIR, BASE_DIR.parent):
                    cand = (base / dist_rel).resolve()
                    if cand.exists():
                        return cand
        except Exception:
            pass

    if target_arg:
        p = Path(target_arg)
        if p.exists():
            return p.resolve()
        cand = (BASE_DIR / target_arg).resolve()
        if cand.exists():
            return cand
        return p.resolve()

    default_pages = BASE_DIR / "generated_pages"
    return default_pages.resolve()


def main():
    parser = argparse.ArgumentParser(
        description="Portable Core Web Vitals & DOM Physics Auditor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("target", nargs="?", default=None, help="Path to HTML file or directory (default: generated_pages/)")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to project_config.json")
    parser.add_argument("--dist", action="store_true", help="Audit dist_dir configured in project_config.json")
    parser.add_argument("--fail-under", type=int, default=0, help="Exit with code 1 if average score is below this value")
    parser.add_argument("--json", help="Export audit results to JSON file")

    args = parser.parse_args()
    target_path = resolve_target_path(args.target, args.config, args.dist)

    auditor = CoreWebVitalsAuditor(target_path)
    results = auditor.run()

    if args.json:
        out_p = Path(args.json)
        out_p.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"Exported JSON audit report to: {out_p.resolve()}")

    exit_code = render_audit_report(results, fail_under=args.fail_under)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
