#!/usr/bin/env python3
"""Toxic Backlink Sentinel & Algorithmic Core Update Detox Engine.

Merged, parameterized engine combining:
1. Backlink CSV forensic analysis:
   - Daily velocity Z-score spike detection (Z > 3.5).
   - Anchor-text Shannon entropy collapse detection (H < 2.5).
   - /24 IPv4 subnet clustering, toxic TLD detection, and spam keyword filtering.
   - RFC-compliant Google Search Console disavow.txt generator preserving
     entries from --existing-disavow.
2. Dead / zero-click URL detox (--dead-csv):
   - Emits Nginx HTTP 410 Gone directives.
   - Emits 301 consolidation map JSON & Nginx 301 rewrite directives.
   - Emits a zero-hardcoding Cloudflare Worker 410/301 edge handler script.
"""

from __future__ import annotations

import argparse
import csv
import ipaddress
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import urlparse

VELOCITY_Z_THRESHOLD = 3.5
ENTROPY_MIN_THRESHOLD = 2.5
TOP_ANCHOR_PCT_THRESHOLD = 35.0
SUBNET_CLUSTER_THRESHOLD = 5
TOXIC_DOMAINS_THRESHOLD = 15

BANNED_TLDS: Set[str] = {
    ".xyz", ".top", ".buzz", ".click", ".ru", ".cc", ".link",
    ".work", ".site", ".fun", ".icu", ".monster", ".gq", ".ml", ".cf",
}

TOXIC_KEYWORDS: Set[str] = {
    "casino", "poker", "viagra", "cialis", "adult", "porn", "crypto-airdrop",
    "payday-loan", "free-hack", "replica-watches", "binary-options", "crack-download",
}


class BacklinkRecord:
    """Normalized backlink row ingested from CSV."""

    def __init__(
        self,
        source_url: str,
        target_url: str = "",
        anchor_text: str = "",
        discovered_date: str = "",
        source_ip: str = "",
    ) -> None:
        self.source_url = source_url.strip()
        self.target_url = target_url.strip()
        self.anchor_text = anchor_text.strip().lower()
        self.discovered_date = discovered_date.strip()[:10] if discovered_date.strip() else ""
        self.source_ip = source_ip.strip()
        self.domain = self._extract_domain(self.source_url)
        self.root_domain = self._extract_root_domain(self.domain)
        self.subnet_24 = self._extract_subnet_24(self.source_ip)

    @staticmethod
    def _extract_domain(url: str) -> str:
        clean = url.split("://")[-1].split("/")[0].split("?")[0].split(":")[0]
        return clean.lower()

    @staticmethod
    def _extract_root_domain(domain: str) -> str:
        parts = [p for p in domain.split(".") if p]
        if len(parts) >= 2:
            return ".".join(parts[-2:])
        return domain

    @staticmethod
    def _extract_subnet_24(ip_str: str) -> Optional[str]:
        if not ip_str:
            return None
        try:
            ip_obj = ipaddress.ip_address(ip_str)
            if isinstance(ip_obj, ipaddress.IPv4Address):
                net = ipaddress.ip_network(f"{ip_str}/24", strict=False)
                return str(net)
        except ValueError:
            return None
        return None


def calculate_shannon_entropy(anchors: Sequence[str]) -> float:
    """Computes Shannon entropy H(A) = -sum(p * log2(p)) in bits."""
    if not anchors:
        return 0.0
    total = len(anchors)
    counts = Counter(anchors)
    entropy = 0.0
    for count in counts.values():
        p = count / total
        if p > 0:
            entropy -= p * math.log2(p)
    return round(entropy, 4)


def calculate_velocity_z_score(
    baseline_counts: Sequence[float],
    current_velocity: float,
) -> float:
    """Computes Z = (v - mu) / sigma against historical daily backlink counts."""
    if not baseline_counts:
        return 0.0
    n = len(baseline_counts)
    mu = sum(baseline_counts) / n
    variance = sum((x - mu) ** 2 for x in baseline_counts) / n
    sigma = math.sqrt(variance)
    if sigma == 0:
        if current_velocity <= mu:
            return 0.0
        return round((current_velocity - mu) / max(mu, 1.0) * 4.0, 2)
    return round((current_velocity - mu) / sigma, 2)


def load_backlink_csv(csv_path: Path) -> List[BacklinkRecord]:
    """Loads backlink records from an arbitrary backlink export CSV."""
    records: List[BacklinkRecord] = []
    with csv_path.open("r", encoding="utf-8", errors="ignore", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            lowered = {str(k).strip().lower(): (v or "") for k, v in row.items() if k is not None}
            source = (
                lowered.get("source url")
                or lowered.get("source_url")
                or lowered.get("referring url")
                or lowered.get("referring_url")
                or lowered.get("url")
                or ""
            )
            if not source.strip():
                continue
            target = lowered.get("target url") or lowered.get("target_url") or ""
            anchor = lowered.get("anchor") or lowered.get("anchor text") or lowered.get("anchor_text") or ""
            date_str = (
                lowered.get("date")
                or lowered.get("first seen")
                or lowered.get("first_seen")
                or lowered.get("discovered_date")
                or ""
            )
            ip_addr = lowered.get("ip") or lowered.get("source_ip") or lowered.get("ip_address") or ""
            records.append(BacklinkRecord(source, target, anchor, date_str, ip_addr))
    return records


def analyze_backlinks(
    records: List[BacklinkRecord],
    brand_anchors: Optional[Set[str]] = None,
    baseline_daily_counts: Optional[List[float]] = None,
    subnet_threshold: int = SUBNET_CLUSTER_THRESHOLD,
) -> Tuple[bool, List[str], Dict[str, Any]]:
    """Analyzes backlink records for velocity spikes, entropy collapse, and subnet clusters."""
    if not records:
        return False, [], {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "total_links_analyzed": 0,
            "attack_detected": False,
            "threat_level": "NOMINAL",
        }

    safe_brand_anchors = {a.strip().lower() for a in (brand_anchors or set()) if a.strip()}
    safe_brand_anchors.update({"", "brand", "website", "homepage"})

    total_links = len(records)
    anchors = [r.anchor_text for r in records if r.anchor_text]
    entropy = calculate_shannon_entropy(anchors)

    unique_domains = {r.domain for r in records if r.domain}
    unique_root_domains = {r.root_domain for r in records if r.root_domain}

    toxic_root_domains: Set[str] = set()
    flagged_domain_reasons: Dict[str, List[str]] = defaultdict(list)

    # Subnet clustering (/24)
    subnet_to_domains: Dict[str, Set[str]] = defaultdict(set)
    for r in records:
        if r.subnet_24 and r.root_domain:
            subnet_to_domains[r.subnet_24].add(r.root_domain)

    suspicious_subnets = {
        net: sorted(doms)
        for net, doms in subnet_to_domains.items()
        if len(doms) >= subnet_threshold
    }
    for net, doms in suspicious_subnets.items():
        for d in doms:
            toxic_root_domains.add(d)
            flagged_domain_reasons[d].append(f"/24 subnet cluster ({net}, {len(doms)} domains)")

    # TLD & toxic keyword checks
    for r in records:
        for tld in BANNED_TLDS:
            if r.domain.endswith(tld):
                toxic_root_domains.add(r.root_domain)
                flagged_domain_reasons[r.root_domain].append(f"toxic TLD ({tld})")
                break
        for kw in TOXIC_KEYWORDS:
            if kw in r.anchor_text:
                toxic_root_domains.add(r.root_domain)
                flagged_domain_reasons[r.root_domain].append(f"spam anchor keyword ({kw})")
                break

    # Anchor concentration
    anchor_counts = Counter(anchors)
    top_anchor, top_count = anchor_counts.most_common(1)[0] if anchor_counts else ("", 0)
    top_anchor_pct = round((top_count / len(anchors)) * 100.0, 2) if anchors else 0.0

    # Velocity Z-score from baseline or CSV date series
    daily_counts: Dict[str, int] = Counter(r.discovered_date for r in records if r.discovered_date)
    if baseline_daily_counts:
        current_vel = float(max(daily_counts.values())) if daily_counts else float(total_links)
        z_score = calculate_velocity_z_score(baseline_daily_counts, current_vel)
    elif len(daily_counts) >= 3:
        ordered_days = sorted(daily_counts.items())
        hist = [float(c) for _, c in ordered_days[:-1]]
        current_vel = float(ordered_days[-1][1])
        z_score = calculate_velocity_z_score(hist, current_vel)
    else:
        z_score = 0.0

    attack_detected = False
    flagged_reasons: List[str] = []

    if z_score > VELOCITY_Z_THRESHOLD:
        attack_detected = True
        flagged_reasons.append(f"Velocity spike: Z-score {z_score} > {VELOCITY_Z_THRESHOLD}")

    if anchors and entropy < ENTROPY_MIN_THRESHOLD and total_links >= 20:
        attack_detected = True
        flagged_reasons.append(f"Anchor entropy collapse: H={entropy} < {ENTROPY_MIN_THRESHOLD}")

    if suspicious_subnets:
        attack_detected = True
        flagged_reasons.append(
            f"/24 subnet link-farm clusters detected: {len(suspicious_subnets)} subnets"
        )

    if len(toxic_root_domains) >= TOXIC_DOMAINS_THRESHOLD:
        attack_detected = True
        flagged_reasons.append(f"Toxic root domain cluster: {len(toxic_root_domains)} domains")

    if top_anchor_pct > TOP_ANCHOR_PCT_THRESHOLD and top_anchor not in safe_brand_anchors:
        attack_detected = True
        flagged_reasons.append(
            f"Exact-match anchor concentration: '{top_anchor}' ({top_anchor_pct}%)"
        )

    metrics = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_links_analyzed": total_links,
        "unique_domains": len(unique_domains),
        "unique_root_domains": len(unique_root_domains),
        "anchor_entropy": entropy,
        "velocity_z_score": z_score,
        "top_anchor": top_anchor,
        "top_anchor_concentration_pct": top_anchor_pct,
        "suspicious_subnets_24": suspicious_subnets,
        "toxic_domains_flagged_count": len(toxic_root_domains),
        "attack_detected": attack_detected,
        "flagged_reasons": flagged_reasons,
        "threat_level": "HIGH_RISK_SIGNALS_DETECTED" if attack_detected else "NOMINAL",
    }
    return attack_detected, sorted(toxic_root_domains), metrics


def parse_existing_disavow(path: Path) -> List[str]:
    """Reads existing disavow.txt entries (preserving domain: and URL lines)."""
    entries: List[str] = []
    if not path.exists():
        return entries
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        entries.append(stripped)
    return entries


def write_disavow_file(
    new_domains: Sequence[str],
    output_path: Path,
    site_domain: str = "example.com",
    existing_disavow_path: Optional[Path] = None,
) -> Tuple[Path, int, int]:
    """Writes a deduplicated Google Search Console disavow.txt preserving existing entries."""
    preserved: List[str] = []
    seen: Set[str] = set()
    if existing_disavow_path and existing_disavow_path.exists():
        for entry in parse_existing_disavow(existing_disavow_path):
            key = entry.lower()
            if key not in seen:
                seen.add(key)
                preserved.append(entry)

    added_count = 0
    new_entries: List[str] = []
    for dom in sorted(set(d.strip().lower() for d in new_domains if d.strip())):
        directive = f"domain:{dom}"
        if directive not in seen:
            seen.add(directive)
            new_entries.append(directive)
            added_count += 1

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    lines = [
        "# ===========================================================================",
        "# GOOGLE SEARCH CONSOLE DISAVOW SPECIFICATION",
        f"# DOMAIN: {site_domain}",
        f"# GENERATED: {timestamp}",
        f"# PRESERVED ENTRIES: {len(preserved)} | NEWLY ADDED: {added_count} | TOTAL: {len(preserved) + added_count}",
        "# ===========================================================================",
        "",
    ]
    if preserved:
        lines.append("# --- Preserved Existing Disavow Directives ---")
        lines.extend(preserved)
        lines.append("")
    if new_entries:
        lines.append("# --- Newly Flagged Toxic Root Domains ---")
        lines.extend(new_entries)
        lines.append("")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path, len(preserved), added_count


def _normalize_path(raw_url: str) -> str:
    parsed = urlparse(raw_url.strip())
    path = parsed.path if parsed.scheme or raw_url.startswith("/") else "/" + raw_url.strip()
    if not path.startswith("/"):
        path = "/" + path
    return path


def process_dead_urls_csv(dead_csv_path: Path) -> Tuple[List[str], Dict[str, str]]:
    """Reads dead/zero-click URL CSV and separates HTTP 410 paths vs 301 targets."""
    gone_paths: List[str] = []
    redirects: Dict[str, str] = {}

    with dead_csv_path.open("r", encoding="utf-8", errors="ignore", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            lowered = {str(k).strip().lower(): (v or "").strip() for k, v in row.items() if k is not None}
            raw_url = lowered.get("url") or lowered.get("path") or lowered.get("source_url") or ""
            if not raw_url:
                continue
            path = _normalize_path(raw_url)
            target = (
                lowered.get("redirect_to")
                or lowered.get("target")
                or lowered.get("target_url")
                or lowered.get("canonical_target")
                or ""
            )
            action = lowered.get("action") or lowered.get("status") or ""
            if target or action == "301":
                if target:
                    redirects[path] = target
                else:
                    gone_paths.append(path)
            else:
                gone_paths.append(path)

    return sorted(set(gone_paths)), dict(sorted(redirects.items()))


def build_nginx_410_and_301(
    gone_paths: Sequence[str],
    redirects: Dict[str, str],
) -> Tuple[str, str]:
    """Generates Nginx 410 Gone rules and Nginx 301 consolidation redirects."""
    ts = datetime.now(timezone.utc).isoformat()
    lines_410 = [
        "# ===========================================================================",
        "# PORTABLE NGINX HTTP 410 GONE PURGE RULES",
        f"# Generated: {ts} | Count: {len(gone_paths)}",
        "# ===========================================================================",
        "",
    ]
    for p in gone_paths:
        clean = p.rstrip("/") or "/"
        lines_410.append(f"location = {clean} {{ return 410; }}")
        if clean != "/":
            lines_410.append(f"location = {clean}/ {{ return 410; }}")

    lines_301 = [
        "# ===========================================================================",
        "# PORTABLE NGINX HTTP 301 CONSOLIDATION REDIRECTS",
        f"# Generated: {ts} | Count: {len(redirects)}",
        "# ===========================================================================",
        "",
    ]
    for src, dst in redirects.items():
        clean = src.rstrip("/") or "/"
        lines_301.append(f"location = {clean} {{ return 301 {dst}; }}")
        if clean != "/":
            lines_301.append(f"location = {clean}/ {{ return 301 {dst}; }}")

    return "\n".join(lines_410) + "\n", "\n".join(lines_301) + "\n"


def build_cloudflare_worker_410(
    gone_paths: Sequence[str],
    redirects: Dict[str, str],
) -> str:
    """Generates a self-contained Cloudflare Worker enforcing 410 Gone & 301 redirects."""
    normalized_gone = sorted({p.rstrip("/") or "/" for p in gone_paths})
    gone_json = json.dumps(normalized_gone, indent=2)
    redirects_json = json.dumps({k.rstrip("/") or "/": v for k, v in redirects.items()}, indent=2)

    return f"""/**
 * Portable Cloudflare Worker: HTTP 410 Gone & 301 Consolidation Edge Handler
 * Generated: {datetime.now(timezone.utc).isoformat()}
 */

const GONE_PATHS = new Set({gone_json});

const REDIRECT_MAP = {redirects_json};

export default {{
  async fetch(request) {{
    const url = new URL(request.url);
    const normalizedPath = url.pathname.length > 1 ? url.pathname.replace(/\\/+$/, "") : "/";

    if (Object.prototype.hasOwnProperty.call(REDIRECT_MAP, normalizedPath)) {{
      const target = REDIRECT_MAP[normalizedPath];
      const dest = target.startsWith("http") ? target : new URL(target, url.origin).toString();
      return Response.redirect(dest, 301);
    }}

    if (GONE_PATHS.has(normalizedPath)) {{
      return new Response("410 Gone - Content Permanently Removed", {{
        status: 410,
        statusText: "Gone",
        headers: {{
          "Content-Type": "text/plain; charset=utf-8",
          "X-Robots-Tag": "noindex, follow",
          "Cache-Control": "public, max-age=86400",
        }},
      }});
    }}

    return fetch(request);
  }},
}};
"""


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Toxic Backlink Sentinel & Algorithmic Detox Engine"
    )
    parser.add_argument("--csv", type=str, default=None, help="Path to backlinks CSV export")
    parser.add_argument("--existing-disavow", type=str, default=None, help="Existing disavow.txt to preserve")
    parser.add_argument("--dead-csv", type=str, default=None, help="CSV of dead/zero-click URLs for 410/301 detox")
    parser.add_argument("--domain", type=str, default=None, help="Site domain for disavow header")
    parser.add_argument("--config", type=str, default=None, help="Optional project_config.json")
    parser.add_argument("--brand-anchors", type=str, default="", help="Comma-separated safe brand anchors")
    parser.add_argument("--baseline", type=str, default=None, help="Comma-separated historical daily backlink counts")
    parser.add_argument("--output-dir", type=str, default="detox_output", help="Output directory (default: detox_output)")
    parser.add_argument("--nginx-410-out", type=str, default=None, help="Override path for Nginx 410 conf")
    parser.add_argument("--redirects-out", type=str, default=None, help="Override path for 301 consolidation JSON")
    parser.add_argument("--worker-out", type=str, default=None, help="Override path for Cloudflare Worker 410 JS")
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args(argv)

    if not args.csv and not args.dead_csv:
        print("[-] Provide at least one of --csv (backlinks) or --dead-csv (410/301 detox).", file=sys.stderr)
        return 2

    cfg: Dict[str, Any] = {}
    if args.config:
        cfg_path = Path(args.config).resolve()
        if not cfg_path.exists():
            print(f"[-] Config file not found: {cfg_path}", file=sys.stderr)
            return 2
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    domain = args.domain or cfg.get("domain_url", "example.com").replace("https://", "").replace("http://", "").strip("/")
    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    summary: Dict[str, Any] = {"domain": domain, "output_dir": str(out_dir)}

    if args.csv:
        csv_path = Path(args.csv).resolve()
        if not csv_path.exists():
            print(f"[-] Backlink CSV not found: {csv_path}", file=sys.stderr)
            return 2
        records = load_backlink_csv(csv_path)
        brand_set = {a.strip().lower() for a in args.brand_anchors.split(",") if a.strip()}
        if cfg.get("brand_name"):
            brand_set.add(str(cfg["brand_name"]).lower())
        baseline = (
            [float(x.strip()) for x in args.baseline.split(",") if x.strip()]
            if args.baseline
            else None
        )
        _, toxic_domains, metrics = analyze_backlinks(
            records,
            brand_anchors=brand_set,
            baseline_daily_counts=baseline,
        )
        disavow_path, preserved_count, added_count = write_disavow_file(
            toxic_domains,
            out_dir / "disavow.txt",
            site_domain=domain,
            existing_disavow_path=Path(args.existing_disavow).resolve() if args.existing_disavow else None,
        )
        metrics["disavow_file"] = str(disavow_path)
        metrics["preserved_disavows"] = preserved_count
        metrics["newly_disavowed"] = added_count
        (out_dir / "backlink_sentinel_report.json").write_text(
            json.dumps(metrics, indent=2), encoding="utf-8"
        )
        summary["backlink_audit"] = metrics

    if args.dead_csv:
        dead_path = Path(args.dead_csv).resolve()
        if not dead_path.exists():
            print(f"[-] Dead URLs CSV not found: {dead_path}", file=sys.stderr)
            return 2
        gone_paths, redirects = process_dead_urls_csv(dead_path)
        nginx_410_str, nginx_301_str = build_nginx_410_and_301(gone_paths, redirects)
        worker_js = build_cloudflare_worker_410(gone_paths, redirects)

        n410_path = Path(args.nginx_410_out).resolve() if args.nginx_410_out else out_dir / "nginx_410_rules.conf"
        n301_path = out_dir / "nginx_301_redirects.conf"
        redir_json_path = Path(args.redirects_out).resolve() if args.redirects_out else out_dir / "301_consolidation_map.json"
        worker_path = Path(args.worker_out).resolve() if args.worker_out else out_dir / "cloudflare_worker_410.js"

        for p in (n410_path, n301_path, redir_json_path, worker_path):
            p.parent.mkdir(parents=True, exist_ok=True)

        n410_path.write_text(nginx_410_str, encoding="utf-8")
        n301_path.write_text(nginx_301_str, encoding="utf-8")
        redir_json_path.write_text(json.dumps(redirects, indent=2), encoding="utf-8")
        worker_path.write_text(worker_js, encoding="utf-8")

        summary["detox"] = {
            "http_410_count": len(gone_paths),
            "http_301_count": len(redirects),
            "nginx_410_path": str(n410_path),
            "nginx_301_path": str(n301_path),
            "consolidation_map_path": str(redir_json_path),
            "cloudflare_worker_path": str(worker_path),
        }

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        if "backlink_audit" in summary:
            ba = summary["backlink_audit"]
            print(
                f"[+] Backlinks analyzed: {ba['total_links_analyzed']} | "
                f"Z={ba['velocity_z_score']} | H={ba['anchor_entropy']} | "
                f"Threat={ba['threat_level']} | Disavow={ba['disavow_file']}"
            )
        if "detox" in summary:
            dx = summary["detox"]
            print(
                f"[+] Detox compiled: {dx['http_410_count']} HTTP 410 rules, "
                f"{dx['http_301_count']} 301 consolidations -> {dx['cloudflare_worker_path']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
