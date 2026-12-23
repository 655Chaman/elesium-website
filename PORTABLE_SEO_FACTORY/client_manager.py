#!/usr/bin/env python3
"""
client_manager.py - Multi-Client Agency Workspace Manager (v3.0)

Lets digital marketing, SEO, and growth agencies manage 5 to 500 isolated client
workspaces inside `PORTABLE_SEO_FACTORY/clients/<slug>/` without polluting the
core toolkit or mixing client configs, audits, snapshots, briefs, or deliverables.

Excluded automatically from commercial release zips by `package_release.py`.

Usage:
  python3 client_manager.py init acme-cloud --brand "Acme Cloud" --domain https://acme-cloud.example --tier standard_credit
  python3 client_manager.py list
  python3 client_manager.py status acme-cloud
  python3 client_manager.py portfolio --json
  python3 client_manager.py audit acme-cloud --repo-root /path/to/acme-repo --expected-months 6 --da 20
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent
CLIENTS_DIR = ROOT / "clients"
SAMPLE_CONFIG = ROOT / "examples" / "sample_project_config.json"

CLIENT_SUBDIRS = (
    "generated_pages",
    "reports",
    "snapshots",
    "briefs",
    "campaigns",
    "exports",
)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    if not slug:
        raise ValueError("Client slug cannot be empty.")
    return slug


def client_dir(slug: str) -> Path:
    return CLIENTS_DIR / slugify(slug)


def load_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def init_client(
    slug: str,
    brand: str,
    domain: str,
    industry: str = "B2B Software & Services",
    currency: str = "USD",
    geo_focus: str = "Global",
    tier: str = "standard_credit",
    retainer_usd: float = 0.0,
    repo_root: str = "",
    da: int = 10,
    expected_months: int = 6,
) -> Path:
    c_slug = slugify(slug)
    c_dir = client_dir(c_slug)
    if c_dir.exists() and (c_dir / "project_config.json").exists():
        raise FileExistsError(f"Client workspace already exists: {c_dir}")

    c_dir.mkdir(parents=True, exist_ok=True)
    for sub in CLIENT_SUBDIRS:
        (c_dir / sub).mkdir(parents=True, exist_ok=True)

    base_cfg = load_json(SAMPLE_CONFIG) if SAMPLE_CONFIG.exists() else {}
    is_wl = tier.lower() == "white_label"
    cfg: Dict[str, Any] = {
        **base_cfg,
        "client_slug": c_slug,
        "brand_name": brand,
        "legal_entity_name": f"{brand}",
        "domain_url": domain.rstrip("/"),
        "primary_industry": industry,
        "currency": currency.upper(),
        "geo_focus": geo_focus,
        "primary_geographic_market": geo_focus,
        "estimated_da": da,
        "expected_timeframe_months": expected_months,
        "attribution_enabled": not is_wl,
        "attribution_mode": "white_label" if is_wl else "standard_credit",
        "attribution_text": "" if is_wl else "SEO & GEO Infrastructure by Elesium",
        "attribution_url": "" if is_wl else "https://elesium.online",
    }
    save_json(c_dir / "project_config.json", cfg)

    meta = {
        "client_slug": c_slug,
        "brand_name": brand,
        "domain_url": domain.rstrip("/"),
        "industry": industry,
        "license_tier": "Tier B (white_label)" if is_wl else "Tier A (standard_credit)",
        "monthly_retainer_usd": retainer_usd,
        "repo_root": repo_root,
        "status": "onboarding",
        "created_at": datetime.date.today().isoformat(),
        "latest_audit_score_120": None,
        "latest_grader_score_10": None,
        "latest_tracking_score_100": None,
        "latest_cro_score_100": None,
        "notes": [],
    }
    save_json(c_dir / "client_meta.json", meta)
    return c_dir


def list_clients() -> List[Dict[str, Any]]:
    if not CLIENTS_DIR.exists():
        return []
    rows: List[Dict[str, Any]] = []
    for d in sorted(CLIENTS_DIR.iterdir()):
        if not d.is_dir():
            continue
        meta_path = d / "client_meta.json"
        if meta_path.exists():
            meta = load_json(meta_path)
            meta["snapshot_count"] = len(list((d / "snapshots").glob("*.json"))) if (d / "snapshots").exists() else 0
            meta["report_count"] = len(list((d / "reports").glob("*"))) if (d / "reports").exists() else 0
            rows.append(meta)
    return rows


def update_client_metric(slug: str, key: str, value: Any, status: Optional[str] = None) -> Dict[str, Any]:
    meta_path = client_dir(slug) / "client_meta.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"Unknown client '{slug}': {meta_path}")
    meta = load_json(meta_path)
    meta[key] = value
    meta["updated_at"] = datetime.date.today().isoformat()
    if status:
        meta["status"] = status
    save_json(meta_path, meta)
    return meta


def audit_client(slug: str, repo_root: Path, expected_months: Optional[float] = None, da: Optional[int] = None) -> Dict[str, Any]:
    c_dir = client_dir(slug)
    cfg_path = c_dir / "project_config.json"
    meta_path = c_dir / "client_meta.json"
    if not cfg_path.exists():
        raise FileNotFoundError(f"Client config not found: {cfg_path}")

    cfg = load_json(cfg_path)
    meta = load_json(meta_path)
    domain = cfg.get("domain_url", "")
    months = expected_months if expected_months is not None else float(cfg.get("expected_timeframe_months", 6))
    est_da = da if da is not None else int(cfg.get("estimated_da", 15))
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    audit_proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "audit_scorecard.py"),
            "--project-root",
            str(repo_root),
            "--domain",
            domain,
            "--expected-months",
            str(months),
            "--da",
            str(est_da),
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if audit_proc.returncode != 0:
        raise RuntimeError(f"audit_scorecard.py failed: {audit_proc.stderr}")

    audit_data = json.loads(audit_proc.stdout)
    audit_out = c_dir / "snapshots" / f"audit_{stamp}.json"
    save_json(audit_out, audit_data)
    save_json(c_dir / "latest_audit.json", audit_data)

    grader_md = c_dir / "reports" / f"brutal_scorecard_{stamp}.md"
    grader_json = c_dir / "snapshots" / f"grader_{stamp}.json"
    grader_proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "brutal_site_grader.py"),
            "--repo-root",
            str(repo_root),
            "--config",
            str(cfg_path),
            "--out-md",
            str(grader_md),
            "--out-json",
            str(grader_json),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    grader_score = None
    if grader_proc.returncode == 0 and grader_json.exists():
        g_data = load_json(grader_json)
        grader_score = g_data.get("overall_score_out_of_10")
        save_json(c_dir / "latest_grader.json", g_data)

    meta["repo_root"] = str(repo_root)
    meta["latest_audit_score_120"] = audit_data.get("overall_score")
    meta["latest_grader_score_10"] = grader_score
    meta["status"] = "audited"
    meta["last_audited_at"] = stamp
    save_json(meta_path, meta)

    return {
        "client_slug": slugify(slug),
        "audit_score_120": audit_data.get("overall_score"),
        "average_score_10": audit_data.get("average_score"),
        "grader_score_10": grader_score,
        "audit_snapshot": str(audit_out),
        "grader_markdown": str(grader_md),
    }


def portfolio_summary() -> Dict[str, Any]:
    clients = list_clients()
    mrr = sum(float(c.get("monthly_retainer_usd", 0) or 0) for c in clients)
    scored = [c["latest_audit_score_120"] for c in clients if isinstance(c.get("latest_audit_score_120"), (int, float))]
    return {
        "total_clients": len(clients),
        "total_mrr_usd": round(mrr, 2),
        "annualized_run_rate_usd": round(mrr * 12, 2),
        "average_audit_score_120": round(sum(scored) / len(scored), 1) if scored else None,
        "clients": clients,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-Client Agency Workspace Manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Create an isolated client workspace")
    p_init.add_argument("slug", help="Short workspace slug (e.g. acme-cloud)")
    p_init.add_argument("--brand", required=True, help="Client brand name")
    p_init.add_argument("--domain", required=True, help="Client canonical URL")
    p_init.add_argument("--industry", default="B2B Software & Services")
    p_init.add_argument("--currency", default="USD")
    p_init.add_argument("--geo-focus", default="Global")
    p_init.add_argument("--tier", choices=("standard_credit", "white_label"), default="standard_credit")
    p_init.add_argument("--retainer-usd", type=float, default=0.0)
    p_init.add_argument("--repo-root", default="")
    p_init.add_argument("--da", type=int, default=10)
    p_init.add_argument("--expected-months", type=int, default=6)

    p_list = sub.add_parser("list", help="List all agency client workspaces")
    p_list.add_argument("--json", action="store_true")

    p_status = sub.add_parser("status", help="Inspect one client workspace")
    p_status.add_argument("slug")
    p_status.add_argument("--json", action="store_true")

    p_audit = sub.add_parser("audit", help="Run baseline audit + snapshot inside client workspace")
    p_audit.add_argument("slug")
    p_audit.add_argument("--repo-root", type=Path, required=True)
    p_audit.add_argument("--expected-months", type=float, default=None)
    p_audit.add_argument("--da", type=int, default=None)
    p_audit.add_argument("--json", action="store_true")

    p_port = sub.add_parser("portfolio", help="Aggregate MRR & health summary across all clients")
    p_port.add_argument("--json", action="store_true")

    p_note = sub.add_parser("note", help="Append timestamped account note")
    p_note.add_argument("slug")
    p_note.add_argument("text")

    p_rm = sub.add_parser("archive", help="Archive (remove) a client workspace")
    p_rm.add_argument("slug")
    p_rm.add_argument("--yes", action="store_true", required=True)

    args = parser.parse_args()

    if args.cmd == "init":
        path = init_client(
            args.slug,
            args.brand,
            args.domain,
            industry=args.industry,
            currency=args.currency,
            geo_focus=args.geo_focus,
            tier=args.tier,
            retainer_usd=args.retainer_usd,
            repo_root=args.repo_root,
            da=args.da,
            expected_months=args.expected_months,
        )
        print(f"[OK] Created client workspace -> {path}")
        return 0

    if args.cmd == "list":
        rows = list_clients()
        if args.json:
            print(json.dumps(rows, indent=2))
            return 0
        if not rows:
            print("No client workspaces found. Run: python3 client_manager.py init <slug> --brand <name> --domain <url>")
            return 0
        print(f"{'SLUG':<20} {'BRAND':<24} {'STATUS':<12} {'AUDIT':<10} {'MRR ($)':>10}  {'DOMAIN'}")
        print("-" * 98)
        for r in rows:
            aud = f"{r['latest_audit_score_120']}/120" if r.get("latest_audit_score_120") is not None else "-"
            print(f"{r['client_slug']:<20} {r['brand_name'][:23]:<24} {r.get('status','-'):<12} {aud:<10} {float(r.get('monthly_retainer_usd',0)):>10.0f}  {r.get('domain_url','')}")
        return 0

    if args.cmd == "status":
        meta_path = client_dir(args.slug) / "client_meta.json"
        if not meta_path.exists():
            print(f"[ERROR] Client workspace not found: {args.slug}", file=sys.stderr)
            return 1
        meta = load_json(meta_path)
        if args.json:
            print(json.dumps(meta, indent=2))
        else:
            print(json.dumps(meta, indent=2))
        return 0

    if args.cmd == "audit":
        res = audit_client(args.slug, args.repo_root.resolve(), args.expected_months, args.da)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"[OK] Audited {res['client_slug']}: {res['audit_score_120']}/120 ({res['average_score_10']}/10 avg) | Grader: {res['grader_score_10']}/10")
            print(f"     Snapshot -> {res['audit_snapshot']}")
            print(f"     Report   -> {res['grader_markdown']}")
        return 0

    if args.cmd == "portfolio":
        summary = portfolio_summary()
        if args.json:
            print(json.dumps(summary, indent=2))
        else:
            print("=" * 72)
            print("  AGENCY PORTFOLIO SUMMARY")
            print("=" * 72)
            print(f"  Active Clients      : {summary['total_clients']}")
            print(f"  Total Monthly MRR   : ${summary['total_mrr_usd']:,.2f}")
            print(f"  Annualized Run Rate : ${summary['annualized_run_rate_usd']:,.2f}")
            print(f"  Avg Audit Score     : {summary['average_audit_score_120']}/120")
            print("=" * 72)
        return 0

    if args.cmd == "note":
        meta_path = client_dir(args.slug) / "client_meta.json"
        if not meta_path.exists():
            print(f"[ERROR] Client workspace not found: {args.slug}", file=sys.stderr)
            return 1
        meta = load_json(meta_path)
        meta.setdefault("notes", []).append({"date": datetime.date.today().isoformat(), "text": args.text})
        save_json(meta_path, meta)
        print(f"[OK] Note recorded for {args.slug}.")
        return 0

    if args.cmd == "archive":
        c_dir = client_dir(args.slug)
        if not c_dir.exists():
            print(f"[ERROR] Client workspace not found: {args.slug}", file=sys.stderr)
            return 1
        shutil.rmtree(c_dir)
        print(f"[OK] Removed client workspace: {c_dir}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
