#!/usr/bin/env python3
"""
self_test.py - Isolated End-to-End Verification Suite for PORTABLE_SEO_FACTORY

Copies the kit into an isolated temporary workspace alongside a realistic sample
repository, executes every core CLI, report exporter, and modular engine, and
asserts:
  - 0 CLI failures
  - 0 AI-slop hits (--strict)
  - 0 JSON-LD Schema AST errors
  - Valid attribution injection (`standard_credit`) and clean removal (`white_label`)
  - 0 leaked founder/client PII strings inside kit templates, examples, or playbooks
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent

EXCLUDED_TOP_LEVEL = {"dist", "generated_reports", "__pycache__", ".pytest_cache"}
EPHEMERAL_ROOT_FILES = {
    "project_config.json",
    "keywords_queue.json",
    "internal_links.json",
    "cwv_audit_report.json",
    "BRUTAL_SEO_GEO_SCORECARD.md",
    "BRUTAL_SEO_GEO_SCORECARD.json",
}

FORBIDDEN_LEAK_PATTERNS = [
    r"\bchaman\b",
    r"\bkrishna\b",
    r"8317329312",
    r"shivamogga",
    r"electrolysis",
    r"elesium-indexnow-key",
]


def run_step(label: str, cmd: List[str], cwd: Path) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError(
            f"[FAIL] {label} exited {proc.returncode}\nCMD: {' '.join(cmd)}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc.returncode, proc.stdout, proc.stderr


def copy_clean_kit(dest_kit: Path) -> None:
    def ignore_fn(directory: str, names: List[str]) -> List[str]:
        rel = Path(directory).relative_to(ROOT) if Path(directory) != ROOT else Path(".")
        ignored: List[str] = []
        for n in names:
            if n in (".DS_Store", "__pycache__", ".pytest_cache") or n.endswith(".pyc"):
                ignored.append(n)
            elif rel == Path(".") and (n in EXCLUDED_TOP_LEVEL or n in EPHEMERAL_ROOT_FILES):
                ignored.append(n)
            elif rel == Path("generated_pages") and n != ".gitkeep":
                ignored.append(n)
        return ignored

    shutil.copytree(ROOT, dest_kit, ignore=ignore_fn)


def scaffold_mock_repo(repo_root: Path) -> None:
    (repo_root / "src" / "pages").mkdir(parents=True, exist_ok=True)
    (repo_root / "public").mkdir(parents=True, exist_ok=True)
    (repo_root / "package.json").write_text(
        json.dumps({"name": "acme-cloud-site", "version": "1.0.0", "scripts": {"build": "next build"}}, indent=2),
        encoding="utf-8",
    )
    (repo_root / "index.html").write_text(
        """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Acme Cloud | Isolated Kubernetes Cost Control</title>
  <meta name="description" content="Cut idle cloud waste with deterministic autoscaling." />
  <link rel="canonical" href="https://acme-cloud.example/" />
</head>
<body>
  <main>
    <h1>Acme Cloud</h1>
    <p>Deterministic Kubernetes workload rightsizing built for finance and platform engineering teams.</p>
    <a href="/solutions/">Explore Solutions</a>
    <a href="/pricing/">View Pricing</a>
  </main>
</body>
</html>
""",
        encoding="utf-8",
    )
    (repo_root / "public" / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://acme-cloud.example/sitemap.xml\n",
        encoding="utf-8",
    )
    (repo_root / "public" / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://acme-cloud.example/</loc></url></urlset>\n',
        encoding="utf-8",
    )


def scan_for_leaks(kit_dir: Path) -> None:
    regex = re.compile("|".join(FORBIDDEN_LEAK_PATTERNS), re.IGNORECASE)
    hits: List[str] = []
    for path in kit_dir.rglob("*"):
        if not path.is_file() or path.name == "self_test.py":
            continue
        if path.suffix.lower() not in {".py", ".md", ".tmpl", ".json", ".html", ".js", ".csv", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for m in regex.finditer(text):
            hits.append(f"{path.relative_to(kit_dir)}: matched '{m.group(0)}'")
    if hits:
        raise AssertionError("PII/client leak scan failed:\n  " + "\n  ".join(hits))


def main() -> int:
    py = sys.executable
    with tempfile.TemporaryDirectory(prefix="portable_seo_selftest_") as tmp:
        workspace = Path(tmp) / "client_repo"
        kit = workspace / "PORTABLE_SEO_FACTORY"
        scaffold_mock_repo(workspace)
        copy_clean_kit(kit)

        cfg = kit / "project_config.json"
        shutil.copy2(kit / "examples" / "sample_project_config.json", cfg)

        artifacts = Path(tmp) / "artifacts"
        artifacts.mkdir(parents=True, exist_ok=True)

        print("1/12 Checking kit for PII/client leakage...")
        scan_for_leaks(kit)

        print("2/12 Running audit_scorecard.py...")
        _, audit_out, _ = run_step(
            "audit_scorecard",
            [py, "audit_scorecard.py", "--project-root", str(workspace), "--domain", "https://acme-cloud.example", "--expected-months", "3", "--da", "15", "--format", "json"],
            kit,
        )
        audit_json_path = artifacts / "audit.json"
        audit_data = json.loads(audit_out)
        assert len(audit_data["dimensions"]) == 12, "Expected 12 dimensions from audit_scorecard.py"
        audit_json_path.write_text(audit_out, encoding="utf-8")

        print("3/12 Running brutal_site_grader.py...")
        grader_md_path = artifacts / "grader.md"
        grader_json_path = artifacts / "grader.json"
        run_step(
            "brutal_site_grader",
            [py, "brutal_site_grader.py", "--repo-root", str(workspace), "--config", str(cfg), "--out-md", str(grader_md_path), "--out-json", str(grader_json_path)],
            kit,
        )
        grader_data = json.loads(grader_json_path.read_text(encoding="utf-8"))
        assert len(grader_data["pillars"]) == 9, "Expected 9 pillars from brutal_site_grader.py"

        print("4/12 Running report_exporter.py (standard_credit + white_label + --self-test)...")
        run_step("report_exporter_builtin", [py, "report_exporter.py", "--self-test"], kit)
        reports_std = artifacts / "reports_std"
        reports_std.mkdir(parents=True, exist_ok=True)
        std_html_path = reports_std / "acme_cloud_executive_report.html"
        std_docx_path = reports_std / "acme_cloud_executive_report.docx"
        run_step(
            "report_exporter_std",
            [
                py,
                "report_exporter.py",
                "--input",
                str(grader_md_path),
                "--brand",
                "Acme Cloud",
                "--prepared-by",
                "Northstar Search",
                "--config",
                str(cfg),
                "--out-html",
                str(std_html_path),
                "--out-docx",
                str(std_docx_path),
            ],
            kit,
        )
        std_html = std_html_path.read_text(encoding="utf-8")
        assert "elesium.online" in std_html, "Standard credit HTML must visibly credit https://elesium.online"

        wl_cfg = artifacts / "white_label_config.json"
        wl_data = json.loads(cfg.read_text(encoding="utf-8"))
        wl_data["attribution_mode"] = "white_label"
        wl_data["attribution_enabled"] = False
        wl_cfg.write_text(json.dumps(wl_data, indent=2), encoding="utf-8")

        reports_wl = artifacts / "reports_wl"
        reports_wl.mkdir(parents=True, exist_ok=True)
        wl_html_path = reports_wl / "acme_cloud_executive_report.html"
        wl_docx_path = reports_wl / "acme_cloud_executive_report.docx"
        run_step(
            "report_exporter_wl",
            [
                py,
                "report_exporter.py",
                "--input",
                str(audit_json_path),
                "--brand",
                "Acme Cloud",
                "--prepared-by",
                "WhiteLabel Ops",
                "--config",
                str(wl_cfg),
                "--out-html",
                str(wl_html_path),
                "--out-docx",
                str(wl_docx_path),
            ],
            kit,
        )
        wl_html = wl_html_path.read_text(encoding="utf-8")
        assert "elesium.online" not in wl_html, "White-label report must strip Elesium attribution"

        print("5/12 Running free_keyword_miner.py (--offline)...")
        run_step(
            "free_keyword_miner",
            [py, "free_keyword_miner.py", "--config", str(cfg), "--offline", "--gsc-csv", str(kit / "examples" / "sample_gsc_queries.csv"), "--out-json", str(artifacts / "mined_kw.json"), "--out-md", str(artifacts / "mined_kw.md")],
            kit,
        )

        print("6/12 Running generator_engine.py --run-all...")
        run_step("generator_engine", [py, "generator_engine.py", "--run-all"], kit)
        gen_pages = sorted((kit / "generated_pages").rglob("*.html"))
        assert len(gen_pages) >= 10, f"Expected >= 10 generated HTML pages, got {len(gen_pages)}"
        first_html = gen_pages[0].read_text(encoding="utf-8")
        assert "https://elesium.online" in first_html, "Generated BOFU HTML must carry visible attribution when standard_credit is enabled"

        print("7/12 Running compliance_gatekeeper.py...")
        run_step("compliance_gatekeeper", [py, "compliance_gatekeeper.py"], kit)

        print("8/12 Running verify_schema_integrity.py...")
        run_step("verify_schema_integrity", [py, "verify_schema_integrity.py"], kit)

        print("9/12 Running core_web_vitals_auditor.py...")
        run_step("core_web_vitals_auditor", [py, "core_web_vitals_auditor.py"], kit)

        print("10/12 Running internal_link_mesh_optimizer.py --scan...")
        run_step("internal_link_mesh_optimizer", [py, "internal_link_mesh_optimizer.py", "--scan"], kit)

        print("11/12 Running engines/geo_anti_slop_sanitizer.py --strict...")
        run_step("geo_anti_slop_sanitizer", [py, "engines/geo_anti_slop_sanitizer.py", "--dir", "generated_pages", "--audit", "--strict"], kit)

        print("12/12 Running remaining engines smoke checks...")
        geo_spec_json = artifacts / "geo_spec.json"
        geo_spec_json.write_text(
            json.dumps(
                {
                    "fanout_clusters": [
                        {
                            "category": "Kubernetes FinOps",
                            "h2_heading": "How does Acme Cloud cut idle Kubernetes compute costs?",
                            "direct_answer": "Acme Cloud profiles live pod telemetry and enforces deterministic node bin-packing in production clusters.",
                            "supporting_specs": ["Rollback SLO: < 30 seconds", "Deployment window: 14 days"],
                            "fanout_queries": ["kubernetes right sizing pricing", "reduce idle eks node cost"],
                        }
                    ]
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        run_step("geo_content_architect", [py, "engines/geo_content_architect.py", "--config", str(cfg), "--input", str(geo_spec_json), "--mode", "fanout", "--output-dir", str(artifacts / "geo_arch")], kit)
        run_step("kml_map_builder", [py, "engines/kml_map_builder.py", "--config", str(cfg), "--output", str(artifacts / "map.kml")], kit)
        run_step("pr_wire_and_entity_engine", [py, "engines/pr_wire_and_entity_engine.py", "--config", str(cfg), "--output-dir", str(artifacts / "pr_entity")], kit)

        catalog_json = artifacts / "catalog.json"
        catalog_json.write_text(
            json.dumps(
                {
                    "items": [
                        {"title": "Kubernetes Cost Guard", "slug": "k8s-cost-guard", "category": "finops", "sector": "saas"},
                        {"title": "Batch Spot Scheduler", "slug": "batch-spot-scheduler", "category": "finops", "sector": "fintech"},
                    ],
                    "facets": {
                        "category": {"finops": {"label": "FinOps Controls", "demand_volume": 1200}},
                        "sector": {"saas": {"label": "SaaS Engineering", "demand_volume": 800}},
                    },
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        run_step("faceted_navigation_engine", [py, "engines/faceted_navigation_engine.py", "--config", str(cfg), "--catalog", str(catalog_json), "--output-dir", str(artifacts / "facets")], kit)

        sample_log = artifacts / "access.log"
        sample_log.write_text('66.249.66.1 - - [01/Dec/2026:10:00:00 +0000] "GET /solutions/ HTTP/1.1" 200 4120 "-" "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"\n', encoding="utf-8")
        run_step("server_log_auditor", [py, "engines/server_log_auditor.py", "--log", str(sample_log), "--output", str(artifacts / "log_audit.json")], kit)

        backlinks_csv = artifacts / "backlinks.csv"
        backlinks_csv.write_text("source_url,target_url,anchor_text,discovered_date,source_ip\nhttps://trusted-partner.com/ref,https://acme-cloud.example/,acme cloud,2026-12-01,203.0.113.10\nhttp://free-casino-pills.xyz/spam,https://acme-cloud.example/,buy cheap,2026-12-01,198.51.100.7\n", encoding="utf-8")
        run_step("toxic_backlink_and_detox", [py, "engines/toxic_backlink_and_detox.py", "--config", str(cfg), "--csv", str(backlinks_csv), "--output-dir", str(artifacts / "detox")], kit)
        run_step("cid_converter", [py, "cid_converter.py", "--hex", "0x80c123456789abcd"], kit)

    print("\nALL 12 ISOLATED SMOKE TESTS PASSED (0 SLOP, 0 SCHEMA ERRORS, 0 LEAKS).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
