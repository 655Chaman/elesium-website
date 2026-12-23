#!/usr/bin/env python3
"""
redirect_migration_validator.py - Zero-Drop Website Migration & 301 Map Engine (v3.0)

Automates zero-loss domain, CMS, and URL structure migrations:
  - Auto-maps old URLs -> new URLs using SequenceMatcher + token Jaccard similarity when --map isn't prebuilt
  - Detects redirect chains (A -> B -> C), circular loops (A -> B -> A), duplicate sources,
    and mass-redirect-to-homepage anti-patterns (soft-404 signal)
  - Exports production redirect configs for:
      * Netlify / Cloudflare Pages (`_redirects`)
      * Cloudflare Bulk Redirects (`cloudflare_bulk_redirects.csv`)
      * Nginx (`nginx_redirects.map`)
      * Vercel (`vercel_redirects.json`)
      * Apache (`.htaccess_redirects`)

Usage:
  python3 engines/redirect_migration_validator.py --csv examples/sample_migration_urls.csv --out-dir dist/migration --json
  python3 engines/redirect_migration_validator.py --old-urls old.txt --new-urls new.txt --out-dir dist/migration
"""

from __future__ import annotations

import argparse
import csv
import difflib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import urlparse


def normalize_path(url: str) -> str:
    s = url.strip()
    if s.startswith(("http://", "https://")):
        parsed = urlparse(s)
        path = parsed.path or "/"
        if parsed.query:
            path += f"?{parsed.query}"
        return path
    return s if s.startswith("/") else f"/{s}"


def path_tokens(path: str) -> Set[str]:
    clean = path.lower().strip("/").replace("-", " ").replace("_", " ").replace("/", " ")
    return {tok for tok in clean.split() if len(tok) > 1 and tok not in {"html", "htm", "php", "index"}}


def suggest_redirects(old_urls: List[str], new_urls: List[str], domain: str = "") -> List[Dict[str, Any]]:
    new_paths = [normalize_path(u) for u in new_urls]
    new_token_map = [(p, path_tokens(p)) for p in new_paths]
    rows: List[Dict[str, Any]] = []

    for old in old_urls:
        op = normalize_path(old)
        otoks = path_tokens(op)
        best_path = "/"
        best_score = 0.0
        for np, ntoks in new_token_map:
            seq_score = difflib.SequenceMatcher(None, op.strip("/"), np.strip("/")).ratio()
            union = otoks | ntoks
            jaccard = (len(otoks & ntoks) / len(union)) if union else 0.0
            score = round(0.55 * jaccard + 0.45 * seq_score, 4)
            if score > best_score:
                best_score = score
                best_path = np
        status = 301 if best_score >= 0.35 else 410
        target = (domain.rstrip("/") + best_path) if (domain and status == 301) else (best_path if status == 301 else "")
        rows.append(
            {
                "old_url": op,
                "new_url": target,
                "status": status,
                "confidence": best_score,
                "review_required": 0.35 <= best_score < 0.65,
            }
        )
    return rows


def load_mapping_csv(csv_path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            old = (r.get("old_url") or r.get("source") or "").strip()
            new = (r.get("new_url") or r.get("target") or "").strip()
            if not old:
                continue
            status_raw = str(r.get("status") or "301").strip()
            status = int(status_raw) if status_raw.isdigit() else 301
            rows.append(
                {
                    "old_url": normalize_path(old),
                    "new_url": normalize_path(new) if (new and not new.startswith("http")) else new,
                    "status": status,
                }
            )
    return rows


def validate_mappings(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    src_to_dst: Dict[str, str] = {}
    duplicates: List[str] = []
    homepage_redirects = 0
    total_301 = 0

    for row in rows:
        src = row["old_url"]
        dst = row.get("new_url", "")
        status = int(row.get("status", 301))

        if src in src_to_dst:
            duplicates.append(src)
            errors.append(f"[DUPLICATE] Source '{src}' appears multiple times.")
        if status in (301, 302, 307, 308):
            if not dst:
                errors.append(f"[MISSING_TARGET] Redirect '{src}' ({status}) has empty target.")
                continue
            dst_norm = normalize_path(dst)
            if src == dst_norm:
                warnings.append(f"[SELF_REDIRECT] '{src}' redirects to itself.")
            src_to_dst[src] = dst_norm
            total_301 += 1
            if dst_norm in ("/", "/index.html"):
                homepage_redirects += 1
            if status in (302, 307):
                warnings.append(f"[TEMP_REDIRECT] '{src}' uses {status}; prefer permanent 301/308 for SEO migrations.")

    # Detect chains and loops
    chains: List[str] = []
    loops: List[str] = []
    for src, dst in src_to_dst.items():
        seen = [src]
        cur = dst
        steps = 0
        while cur in src_to_dst and steps < 10:
            if cur in seen:
                loops.append(" -> ".join(seen + [cur]))
                errors.append(f"[LOOP] Circular redirect detected: {' -> '.join(seen + [cur])}")
                break
            seen.append(cur)
            cur = src_to_dst[cur]
            steps += 1
        if steps > 0 and not (loops and cur in seen[:-1]):
            chain_str = " -> ".join(seen + [cur])
            chains.append(chain_str)
            warnings.append(f"[CHAIN] Collapse multi-hop redirect directly to '{cur}': {chain_str}")

    if total_301 >= 5 and homepage_redirects / max(total_301, 1) > 0.30:
        pct = round(100.0 * homepage_redirects / total_301, 1)
        warnings.append(
            f"[SOFT_404_RISK] {pct}% of redirects point to homepage '/'. Google treats mass homepage redirects as soft 404s."
        )

    score = max(0, 100 - len(errors) * 20 - len(warnings) * 5)
    return {
        "total_rules": len(rows),
        "redirect_rules": total_301,
        "gone_410_rules": sum(1 for r in rows if int(r.get("status", 301)) == 410),
        "homepage_redirects": homepage_redirects,
        "chains_detected": len(chains),
        "loops_detected": len(loops),
        "duplicates_detected": len(duplicates),
        "errors": errors,
        "warnings": warnings,
        "score": score,
        "status": "PASS" if not errors else "FAIL",
    }


def export_formats(rows: List[Dict[str, Any]], out_dir: Path, domain: str = "") -> Dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    netlify_lines: List[str] = []
    nginx_lines = ["# Auto-generated exact-match Nginx redirect map", "map $uri $migration_target {"]
    htaccess_lines = ["# Apache mod_rewrite 301/410 Migration Rules", "RewriteEngine On"]
    vercel_redirects: List[Dict[str, Any]] = []
    cf_rows: List[Tuple[str, str, int]] = []

    base_host = domain.rstrip("/") if domain else "https://example.com"
    for r in rows:
        src = r["old_url"]
        dst = r.get("new_url", "")
        status = int(r.get("status", 301))
        if status == 410:
            netlify_lines.append(f"{src} /404.html 410")
            htaccess_lines.append(f"RewriteRule ^{src.lstrip('/')}$ - [G,L]")
            continue
        if not dst:
            continue
        netlify_lines.append(f"{src} {dst} {status}")
        nginx_lines.append(f"    {src} {dst};")
        esc_src = src.lstrip("/").replace(".", r"\.")
        htaccess_lines.append(f"RewriteRule ^{esc_src}$ {dst} [R={status},L]")
        vercel_redirects.append({"source": src, "destination": dst, "permanent": status in (301, 308)})
        full_src = src if src.startswith("http") else f"{base_host}{src}"
        full_dst = dst if dst.startswith("http") else f"{base_host}{dst}"
        cf_rows.append((full_src, full_dst, status))

    nginx_lines.append("}")

    paths = {
        "netlify_cloudflare_pages": str(out_dir / "_redirects"),
        "nginx_map": str(out_dir / "nginx_redirects.map"),
        "vercel_json": str(out_dir / "vercel_redirects.json"),
        "apache_htaccess": str(out_dir / ".htaccess_redirects"),
        "cloudflare_bulk_csv": str(out_dir / "cloudflare_bulk_redirects.csv"),
    }
    Path(paths["netlify_cloudflare_pages"]).write_text("\n".join(netlify_lines) + "\n", encoding="utf-8")
    Path(paths["nginx_map"]).write_text("\n".join(nginx_lines) + "\n", encoding="utf-8")
    Path(paths["vercel_json"]).write_text(json.dumps({"redirects": vercel_redirects}, indent=2) + "\n", encoding="utf-8")
    Path(paths["apache_htaccess"]).write_text("\n".join(htaccess_lines) + "\n", encoding="utf-8")

    with Path(paths["cloudflare_bulk_csv"]).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for src, dst, st in cf_rows:
            w.writerow([src, dst, st, "false", "false", "true", "false"])

    return paths


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Zero-Drop Migration & Redirect Chain/Loop Validator")
    parser.add_argument("--csv", type=Path, default=None, help="Existing redirect CSV (old_url,new_url,status)")
    parser.add_argument("--old-urls", type=Path, default=None, help="Line-delimited legacy URL list for auto-matching")
    parser.add_argument("--new-urls", type=Path, default=None, help="Line-delimited destination URL list for auto-matching")
    parser.add_argument("--domain", default="", help="Target canonical base domain (e.g. https://acme.example)")
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory to write multi-platform redirect configs")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on loops/duplicates/missing targets")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.csv:
        rows = load_mapping_csv(args.csv)
    elif args.old_urls and args.new_urls:
        old_list = [ln.strip() for ln in args.old_urls.read_text(encoding="utf-8").splitlines() if ln.strip()]
        new_list = [ln.strip() for ln in args.new_urls.read_text(encoding="utf-8").splitlines() if ln.strip()]
        rows = suggest_redirects(old_list, new_list, domain=args.domain)
    else:
        print("Error: supply --csv OR both --old-urls and --new-urls.", file=sys.stderr)
        return 2

    report = validate_mappings(rows)
    report["sample_rules"] = rows[:10]
    if args.out_dir:
        report["exports"] = export_formats(rows, args.out_dir, domain=args.domain)
        (args.out_dir / "migration_audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[MIGRATION] {report['status']} | Score: {report['score']}/100 | Rules: {report['total_rules']} | Chains: {report['chains_detected']} | Loops: {report['loops_detected']}")
        for e in report["errors"]:
            print(f"  [ERROR] {e}")
        for w in report["warnings"]:
            print(f"  [WARN]  {w}")

    return 1 if (args.strict and report["errors"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
