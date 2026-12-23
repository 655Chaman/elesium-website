#!/usr/bin/env python3
"""
mcp_server.py - Native Stdio JSON-RPC 2.0 MCP Server for Portable SEO & GEO Factory (v3.2)

Exposes the agency operating system directly as callable MCP tools inside
Claude Code, Cursor, Gemini CLI, Codex, Windsurf, and Google Antigravity
using 100% Python stdlib (zero external pip installs required!).

Tools exposed:
  1. audit_repository        -> 12-dimension SEO+GEO audit scorecard
  2. validate_schema         -> Schema.org v30.1 AST & deprecation linter
  3. audit_tracking          -> GA4 / GTM / Consent Mode v2 / CAPI auditor
  4. audit_cro_page          -> 12-point CRO heuristic page grader
  5. analyze_ab_test         -> Two-proportion z-test + SRM detector
  6. calculate_paid_economics-> MER, Break-Even ROAS, Target CPA, LTV:CAC
  7. forecast_agency_roi     -> 12-month Conservative/Base/Aggressive forecast
  8. audit_email_deliverability -> SPF/DKIM/DMARC/RFC 8058 compliance check
  9. lint_anti_slop          -> Anti-slop banned lexicon check on directory
 10. list_agency_clients     -> Multi-client portfolio summary
 11. score_rank_rent_niche   -> DLA Kill Score (0-100), Paid CAC anchor & Title Cloud optimizer
 12. check_emd_anchors       -> EMD Penguin anchor-text ratio safety checker (1:2:1:1)
 13. plan_ai_seo_clusters    -> Competitor CSV -> Geo-Intent clusters -> INURL/INTITLE -> site_plan.json
 14. diagnose_lead_funnel    -> Backward funnel, Double-CVR, dual-line rank trust & redacted link report

Usage:
  python3 PORTABLE_SEO_FACTORY/mcp_server.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent
PROTOCOL_VERSION = "2024-11-05"

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "audit_repository",
        "description": "Run the 12-dimension deterministic SEO + GEO scorecard against a repository.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_root": {"type": "string", "description": "Absolute or relative path to target repo."},
                "domain": {"type": "string", "default": ""},
                "expected_months": {"type": "number", "default": 6},
                "da": {"type": "integer", "default": 15},
            },
            "required": ["project_root"],
        },
    },
    {
        "name": "validate_schema",
        "description": "Lint JSON-LD blocks inside an HTML directory against Schema.org v30.1 and 2026 deprecations.",
        "inputSchema": {
            "type": "object",
            "properties": {"html_dir": {"type": "string"}},
            "required": ["html_dir"],
        },
    },
    {
        "name": "audit_tracking",
        "description": "Audit a repo and/or GTM container JSON for GA4, Consent Mode v2, sGTM, and Meta CAPI dedup.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo_root": {"type": "string"},
                "gtm_json": {"type": "string"},
            },
        },
    },
    {
        "name": "audit_cro_page",
        "description": "Score a landing page HTML file across 12 conversion-rate-optimization heuristics.",
        "inputSchema": {
            "type": "object",
            "properties": {"html_path": {"type": "string"}},
            "required": ["html_path"],
        },
    },
    {
        "name": "analyze_ab_test",
        "description": "Run a two-proportion z-test, 95% CI, and Chi-Square SRM check on an A/B experiment.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "c_vis": {"type": "integer"},
                "c_conv": {"type": "integer"},
                "t_vis": {"type": "integer"},
                "t_conv": {"type": "integer"},
            },
            "required": ["c_vis", "c_conv", "t_vis", "t_conv"],
        },
    },
    {
        "name": "calculate_paid_economics",
        "description": "Calculate Break-Even ROAS, MER, Target CPA/CPL, and LTV:CAC health.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "aov": {"type": "number"},
                "margin": {"type": "number"},
                "ltv": {"type": "number"},
                "ad_spend": {"type": "number"},
                "revenue": {"type": "number"},
                "customers": {"type": "integer", "default": 10},
            },
            "required": ["aov", "margin", "ltv", "ad_spend", "revenue"],
        },
    },
    {
        "name": "forecast_agency_roi",
        "description": "Generate 12-month Conservative/Base/Aggressive ROI forecast and agency gross margin.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "visits": {"type": "integer"},
                "cvr": {"type": "number"},
                "close_rate": {"type": "number"},
                "acv": {"type": "number"},
                "retainer": {"type": "number"},
            },
            "required": ["visits", "cvr", "close_rate", "acv", "retainer"],
        },
    },
    {
        "name": "audit_email_deliverability",
        "description": "Validate SPF, DKIM, DMARC, RFC 8058 one-click unsubscribe, and spam complaint ceiling.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "spf": {"type": "string", "default": ""},
                "dmarc": {"type": "string", "default": ""},
                "dkim_present": {"type": "boolean", "default": False},
                "one_click_unsub": {"type": "boolean", "default": False},
                "complaint_rate": {"type": "number", "default": 0.0},
            },
        },
    },
    {
        "name": "lint_anti_slop",
        "description": "Audit generated HTML/Markdown directory with the anti-slop sanitizer.",
        "inputSchema": {
            "type": "object",
            "properties": {"target_dir": {"type": "string"}},
            "required": ["target_dir"],
        },
    },
    {
        "name": "list_agency_clients",
        "description": "Return the multi-client portfolio MRR and health summary.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "score_rank_rent_niche",
        "description": "Evaluate Rank & Rent / Digital Lead Asset candidates for Kill Score (0-100), Paid-Ads CAC anchor, and Anti-'Near Me' Title Cloud optimization.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "candidates_json": {"type": "string", "description": "Path to JSON file containing niche candidates and optional title_cloud_phrases."},
            },
            "required": ["candidates_json"],
        },
    },
    {
        "name": "check_emd_anchors",
        "description": "Audit planned or live backlink anchor texts on an EMD against the safe 1 exact : 2 LSI : 1 bare URL : 1 generic mix.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {"type": "string"},
                "keyword": {"type": "string"},
                "anchors": {"type": "string", "description": "Comma-separated list of anchor texts."},
                "is_emd": {"type": "boolean", "default": True},
            },
            "required": ["domain", "keyword", "anchors"],
        },
    },
    {
        "name": "plan_ai_seo_clusters",
        "description": "Filter competitor keywords for geo buyer intent, compute intitle/inurl ratios, size copy depth by unique words, and emit cannibalization-checked page clusters + site_plan.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_path": {"type": "string"},
                "city": {"type": "string"},
                "niche": {"type": "string"},
                "primary_keyword": {"type": "string", "default": ""},
                "strategy": {"type": "string", "default": "DTB"},
            },
            "required": ["input_path", "city", "niche"],
        },
    },
    {
        "name": "diagnose_lead_funnel",
        "description": "Run backward Traffic->Conversion->Lead diagnostics, Double-CVR leverage, dual-line rank stability check, and client-safe redacted link-impact summary.",
        "inputSchema": {
            "type": "object",
            "properties": {"input_json": {"type": "string"}},
            "required": ["input_json"],
        },
    },
]


def _run_py(script: str, args: List[str]) -> str:
    proc = subprocess.run([sys.executable, str(ROOT / script), *args], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return json.dumps({"error": proc.stderr.strip() or proc.stdout.strip(), "exit_code": proc.returncode})
    return proc.stdout.strip()


def call_tool(name: str, args: Dict[str, Any]) -> str:
    if name == "audit_repository":
        cmd = ["--project-root", str(args["project_root"]), "--expected-months", str(args.get("expected_months", 6)), "--da", str(args.get("da", 15)), "--format", "json"]
        if args.get("domain"):
            cmd += ["--domain", str(args["domain"])]
        return _run_py("audit_scorecard.py", cmd)
    if name == "validate_schema":
        return _run_py("engines/schema_factory.py", ["--lint-dir", str(args["html_dir"]), "--json"])
    if name == "audit_tracking":
        cmd: List[str] = ["--json"]
        if args.get("repo_root"):
            cmd += ["--repo-root", str(args["repo_root"])]
        if args.get("gtm_json"):
            cmd += ["--gtm-json", str(args["gtm_json"])]
        return _run_py("engines/tracking_and_analytics_auditor.py", cmd)
    if name == "audit_cro_page":
        return _run_py("engines/cro_and_landing_auditor.py", ["--html", str(args["html_path"]), "--json"])
    if name == "analyze_ab_test":
        return _run_py(
            "engines/cro_and_landing_auditor.py",
            ["--ab", "--c-vis", str(args["c_vis"]), "--c-conv", str(args["c_conv"]), "--t-vis", str(args["t_vis"]), "--t-conv", str(args["t_conv"]), "--json"],
        )
    if name == "calculate_paid_economics":
        return _run_py(
            "engines/paid_media_architect.py",
            ["--economics", "--aov", str(args["aov"]), "--margin", str(args["margin"]), "--ltv", str(args["ltv"]), "--ad-spend", str(args["ad_spend"]), "--revenue", str(args["revenue"]), "--customers", str(args.get("customers", 10)), "--json"],
        )
    if name == "forecast_agency_roi":
        return _run_py(
            "engines/agency_proposal_and_roi_forecaster.py",
            ["--visits", str(args["visits"]), "--cvr", str(args["cvr"]), "--close-rate", str(args["close_rate"]), "--acv", str(args["acv"]), "--retainer", str(args["retainer"]), "--json"],
        )
    if name == "audit_email_deliverability":
        cmd = ["--audit-dns", "--spf", str(args.get("spf", "")), "--dmarc", str(args.get("dmarc", "")), "--complaint-rate", str(args.get("complaint_rate", 0.0)), "--json"]
        if args.get("dkim_present"):
            cmd.append("--dkim-present")
        if args.get("one_click_unsub"):
            cmd.append("--one-click-unsub")
        return _run_py("engines/lifecycle_email_and_outreach_builder.py", cmd)
    if name == "lint_anti_slop":
        return _run_py("engines/geo_anti_slop_sanitizer.py", ["--dir", str(args["target_dir"]), "--audit", "--json"])
    if name == "list_agency_clients":
        return _run_py("client_manager.py", ["portfolio", "--json"])
    if name == "score_rank_rent_niche":
        return _run_py("engines/rank_rent_niche_scorer.py", ["--candidates", str(args["candidates_json"]), "--json"])
    if name == "check_emd_anchors":
        cmd = ["--check-anchors", "--domain", str(args["domain"]), "--keyword", str(args["keyword"]), "--anchors", str(args["anchors"]), "--json"]
        if args.get("is_emd") is False:
            cmd.append("--not-emd")
        return _run_py("engines/rank_rent_niche_scorer.py", cmd)
    if name == "plan_ai_seo_clusters":
        cmd = [
            "--input", str(args["input_path"]),
            "--city", str(args["city"]),
            "--niche", str(args["niche"]),
            "--strategy", str(args.get("strategy", "DTB")),
            "--json",
        ]
        if args.get("primary_keyword"):
            cmd += ["--primary-keyword", str(args["primary_keyword"])]
        return _run_py("engines/ai_seo_cluster_planner.py", cmd)
    if name == "diagnose_lead_funnel":
        return _run_py("engines/lead_gen_diagnostics.py", ["--input", str(args["input_json"]), "--json"])
    raise ValueError(f"Unknown MCP tool: {name}")


def handle_request(req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    method = req.get("method")
    req_id = req.get("id")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "portable-seo-geo-factory", "version": "3.2.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params", {})
        name = params.get("name", "")
        arguments = params.get("arguments", {}) or {}
        try:
            output = call_tool(name, arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": output}], "isError": False},
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": str(e)}], "isError": True},
            }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if req_id is None:
        return None
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> int:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except Exception:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
