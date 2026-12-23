#!/usr/bin/env python3
"""
self_test.py - Isolated 22-Gate End-to-End Verification Suite for PORTABLE_SEO_FACTORY v3.2

Copies the kit into an isolated temporary workspace alongside a realistic sample
repository, executes every core CLI, v3.2 agency & AI Local SEO engine, one-command
`ai-seo-kit` pipeline, live HTTP crawler, interactive HTML dashboard, native MCP
JSON-RPC 2.0 server (14 tools), and 10 calculators, asserting:
  - 0 CLI failures
  - 0 AI-slop hits (--strict)
  - 0 JSON-LD Schema AST errors (zero deprecated FAQPage in DLA output)
  - Valid attribution (`standard_credit`) and clean removal (`white_label`)
  - 0 leaked founder/client PII or third-party course/tool promo strings inside kit files
  - 0 raw private backlink URLs leaked in client-safe link-impact reports
"""

from __future__ import annotations

import functools
import http.server
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent

EXCLUDED_TOP_LEVEL = {"dist", "generated_reports", "__pycache__", ".pytest_cache", "clients", "snapshots"}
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
    r"herc\s*magnus",
    r"xagio",
    r"ringrobin",
    r"killer\s*emd",
    r"leadsmart",
    r"imarketing\.courses",
]


def run_step(label: str, cmd: List[str], cwd: Path, expect_fail: bool = False) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    if expect_fail:
        if proc.returncode == 0:
            raise AssertionError(f"[FAIL] {label} unexpectedly succeeded!\nCMD: {' '.join(cmd)}")
        return proc.returncode, proc.stdout, proc.stderr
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
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Acme Cloud | Isolated Kubernetes Cost Control</title>
  <meta name="description" content="Cut idle cloud waste with deterministic autoscaling." />
  <link rel="canonical" href="https://acme-cloud.example/" />
</head>
<body>
  <main>
    <h1>Cut Idle Kubernetes Spend In 14 Days</h1>
    <p>Deterministic workload rightsizing built for finance and platform engineering teams.</p>
    <a href="/audit/">Request Free Audit</a>
    <p>Pricing starts at $2,500 fixed fee with a 14-day shadow-mode guarantee. Trusted by 40+ B2B client teams.</p>
    <h2>FAQ</h2>
    <p>Not right for hobby clusters under $2k/mo spend.</p>
    <a href="/audit/">Book Audit Now</a>
    <footer><a href="/privacy/">Privacy</a> <a href="/terms/">Terms</a></footer>
  </main>
</body>
</html>
""",
        encoding="utf-8",
    )
    (repo_root / "public" / "robots.txt").write_text(
        "User-agent: *\nContent-signal: search=yes, ai-input=yes, ai-train=no, use=reference\nAllow: /\nSitemap: https://acme-cloud.example/sitemap.xml\n",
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
        if path.suffix.lower() not in {".py", ".md", ".tmpl", ".json", ".html", ".js", ".csv", ".txt", ".yml"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for m in regex.finditer(text):
            hits.append(f"{path.relative_to(kit_dir)}: matched '{m.group(0)}'")
    if hits:
        raise AssertionError("PII/client leak scan failed:\n  " + "\n  ".join(hits))


def test_mcp_stdio(kit: Path) -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "analyze_ab_test", "arguments": {"c_vis": 5000, "c_conv": 120, "t_vis": 5000, "t_conv": 170}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "calculate_paid_economics", "arguments": {"aov": 200, "margin": 0.65, "ltv": 600, "ad_spend": 10000, "revenue": 45000, "customers": 50}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "check_emd_anchors", "arguments": {"domain": "austinplumbing.com", "keyword": "plumbing austin", "anchors": "plumbing austin,plumbing austin,plumbing austin,plumbing austin,click here"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "check_emd_anchors", "arguments": {"domain": "austinplumbing.com", "keyword": "plumbing austin", "anchors": "plumbing austin,licensed plumber austin,best emergency plumbing tx,https://austinplumbing.com,click here"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "plan_ai_seo_clusters", "arguments": {"input_path": str(kit / "examples" / "sample_competitor_keywords.csv"), "city": "Austin, TX", "niche": "plumbing", "primary_keyword": "plumbing company austin"}}},
        {"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "diagnose_lead_funnel", "arguments": {"input_json": str(kit / "examples" / "sample_lead_diagnostics.json")}}},
    ]
    payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    proc = subprocess.run([sys.executable, str(kit / "mcp_server.py")], input=payload, capture_output=True, text=True, cwd=str(kit))
    assert proc.returncode == 0, f"mcp_server exited {proc.returncode}: {proc.stderr}"
    responses = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
    by_id = {r["id"]: r for r in responses if "id" in r}
    assert by_id[1]["result"]["serverInfo"]["version"] == "3.2.0"
    assert len(by_id[2]["result"]["tools"]) == 14
    ab_res = json.loads(by_id[3]["result"]["content"][0]["text"])
    assert ab_res["ab_test"]["verdict"] == "SHIP_TREATMENT", f"Unexpected AB MCP verdict: {ab_res}"
    econ_res = json.loads(by_id[4]["result"]["content"][0]["text"])
    assert econ_res["unit_economics"]["mer_blended_roas"] == 4.5
    bad_anchor = json.loads(by_id[5]["result"]["content"][0]["text"])
    assert bad_anchor["anchor_audit"]["status"] == "OVER_ANCHOR_RISK"
    good_anchor = json.loads(by_id[6]["result"]["content"][0]["text"])
    assert good_anchor["anchor_audit"]["status"] == "SAFE"
    cl_res = json.loads(by_id[7]["result"]["content"][0]["text"])
    assert cl_res["planned_page_count"] >= 3 and cl_res["excluded_count"] >= 4
    ld_res = json.loads(by_id[8]["result"]["content"][0]["text"])
    assert ld_res["dual_rank"]["status"] == "CONFIRMED_TRUSTED"


def test_live_crawler_local(kit: Path, site_dir: Path) -> None:
    (site_dir / "llms.txt").write_text("# Acme Cloud\n\n> Isolated Kubernetes FinOps.\n\nBase URL: http://127.0.0.1/\n", encoding="utf-8")
    (site_dir / "robots.txt").write_text("User-Agent: *\nContent-signal: search=yes, ai-input=yes, ai-train=no, use=reference\nAllow: /\nSitemap: http://127.0.0.1/sitemap.xml\n", encoding="utf-8")
    (site_dir / "sitemap.xml").write_text('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>http://127.0.0.1/</loc></url></urlset>', encoding="utf-8")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site_dir))

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(site_dir), **kwargs)

        def log_message(self, format, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        _, out, _ = run_step("live_site_crawler", [sys.executable, "engines/live_site_crawler.py", "--url", f"http://127.0.0.1:{port}/", "--max-pages", "5", "--delay", "0", "--json"], kit)
        rep = json.loads(out)
        assert rep["robots_txt"]["has_content_signal"] is True
        assert rep["llms_txt"]["present"] is True and rep["llms_txt"]["has_h1"] is True
        assert rep["sitemap_xml"]["present"] is True
        assert rep["pages_crawled"] >= 1
    finally:
        server.shutdown()
        server.server_close()


def main() -> int:
    py = sys.executable
    with tempfile.TemporaryDirectory(prefix="portable_seo_v3_selftest_") as tmp:
        workspace = Path(tmp) / "client_repo"
        kit = workspace / "PORTABLE_SEO_FACTORY"
        scaffold_mock_repo(workspace)
        copy_clean_kit(kit)

        cfg = kit / "project_config.json"
        shutil.copy2(kit / "examples" / "sample_project_config.json", cfg)
        artifacts = Path(tmp) / "artifacts"
        artifacts.mkdir(parents=True, exist_ok=True)

        print("1/22 PII/client & third-party promo leak scan across all kit files...")
        scan_for_leaks(kit)

        print("2/22 Running factory.py doctor...")
        run_step("factory_doctor", [py, "factory.py", "doctor"], kit)

        print("3/22 Running audit_scorecard.py + brutal_site_grader.py...")
        _, audit_out, _ = run_step("audit_scorecard", [py, "audit_scorecard.py", "--project-root", str(workspace), "--domain", "https://acme-cloud.example", "--expected-months", "3", "--da", "15", "--format", "json"], kit)
        audit_json = artifacts / "audit.json"
        audit_json.write_text(audit_out, encoding="utf-8")
        assert len(json.loads(audit_out)["dimensions"]) == 12
        grader_md = artifacts / "grader.md"
        grader_json = artifacts / "grader.json"
        run_step("brutal_site_grader", [py, "brutal_site_grader.py", "--repo-root", str(workspace), "--config", str(cfg), "--out-md", str(grader_md), "--out-json", str(grader_json)], kit)
        assert len(json.loads(grader_json.read_text(encoding="utf-8"))["pillars"]) == 9

        print("4/22 Running report_exporter.py (standard_credit + white_label + --self-test)...")
        run_step("report_exporter_builtin", [py, "report_exporter.py", "--self-test"], kit)
        std_html_p, std_docx_p = artifacts / "std.html", artifacts / "std.docx"
        run_step("report_exporter_std", [py, "report_exporter.py", "--input", str(grader_md), "--brand", "Acme Cloud", "--prepared-by", "Northstar Search", "--config", str(cfg), "--out-html", str(std_html_p), "--out-docx", str(std_docx_p)], kit)
        assert "elesium.online" in std_html_p.read_text(encoding="utf-8")
        wl_cfg = artifacts / "wl_config.json"
        wl_data = json.loads(cfg.read_text(encoding="utf-8"))
        wl_data["attribution_mode"] = "white_label"
        wl_data["attribution_enabled"] = False
        wl_cfg.write_text(json.dumps(wl_data, indent=2), encoding="utf-8")
        wl_html_p, wl_docx_p = artifacts / "wl.html", artifacts / "wl.docx"
        run_step("report_exporter_wl", [py, "report_exporter.py", "--input", str(audit_json), "--brand", "Acme Cloud", "--prepared-by", "WhiteLabel Ops", "--config", str(wl_cfg), "--out-html", str(wl_html_p), "--out-docx", str(wl_docx_p)], kit)
        assert "elesium.online" not in wl_html_p.read_text(encoding="utf-8")

        print("5/22 Running keyword miner + generator + 12-gate compliance + schema AST + CWV + links + strict anti-slop...")
        run_step("free_keyword_miner", [py, "free_keyword_miner.py", "--config", str(cfg), "--offline", "--gsc-csv", str(kit / "examples" / "sample_gsc_queries.csv"), "--out-json", str(artifacts / "kw.json"), "--out-md", str(artifacts / "kw.md")], kit)
        run_step("generator_engine", [py, "generator_engine.py", "--run-all"], kit)
        gen_pages = sorted((kit / "generated_pages").rglob("*.html"))
        assert len(gen_pages) >= 10
        assert "https://elesium.online" in gen_pages[0].read_text(encoding="utf-8")
        run_step("compliance_gatekeeper", [py, "compliance_gatekeeper.py"], kit)
        run_step("verify_schema_integrity", [py, "verify_schema_integrity.py"], kit)
        run_step("core_web_vitals_auditor", [py, "core_web_vitals_auditor.py"], kit)
        run_step("internal_link_mesh_optimizer", [py, "internal_link_mesh_optimizer.py", "--scan"], kit)
        run_step("geo_anti_slop_sanitizer", [py, "engines/geo_anti_slop_sanitizer.py", "--dir", "generated_pages", "--audit", "--strict"], kit)

        print("6/22 Running v2 engines (geo_content_architect, kml, pr_wire, facets, logs, detox, cid)...")
        geo_spec = artifacts / "geo_spec.json"
        geo_spec.write_text(json.dumps({"fanout_clusters": [{"category": "FinOps", "h2_heading": "How does Acme Cloud cut idle Kubernetes costs?", "direct_answer": "Acme Cloud profiles live pod telemetry and rightsizes nodes automatically.", "supporting_specs": ["Rollback SLO: < 30s"], "fanout_queries": ["kubernetes rightsizing pricing"]}]}), encoding="utf-8")
        run_step("geo_content_architect", [py, "engines/geo_content_architect.py", "--config", str(cfg), "--input", str(geo_spec), "--mode", "fanout", "--output-dir", str(artifacts / "geo_arch")], kit)
        run_step("kml_map_builder", [py, "engines/kml_map_builder.py", "--config", str(cfg), "--output", str(artifacts / "map.kml")], kit)
        run_step("pr_wire_and_entity_engine", [py, "engines/pr_wire_and_entity_engine.py", "--config", str(cfg), "--output-dir", str(artifacts / "pr_entity")], kit)
        cat_json = artifacts / "catalog.json"
        cat_json.write_text(json.dumps({"items": [{"title": "K8s Guard", "slug": "k8s-guard", "category": "finops", "sector": "saas"}], "facets": {"category": {"finops": {"label": "FinOps", "demand_volume": 1200}}}}), encoding="utf-8")
        run_step("faceted_navigation_engine", [py, "engines/faceted_navigation_engine.py", "--config", str(cfg), "--catalog", str(cat_json), "--output-dir", str(artifacts / "facets")], kit)
        slog = artifacts / "access.log"
        slog.write_text('66.249.66.1 - - [01/Dec/2026:10:00:00 +0000] "GET /solutions/ HTTP/1.1" 200 4120 "-" "Googlebot/2.1"\n', encoding="utf-8")
        run_step("server_log_auditor", [py, "engines/server_log_auditor.py", "--log", str(slog), "--output", str(artifacts / "log.json")], kit)
        bl = artifacts / "backlinks.csv"
        bl.write_text("source_url,target_url,anchor_text,discovered_date,source_ip\nhttps://trusted.com/a,https://acme-cloud.example/,acme cloud,2026-12-01,203.0.113.1\nhttp://free-casino.xyz/s,https://acme-cloud.example/,buy,2026-12-01,198.51.100.2\n", encoding="utf-8")
        run_step("toxic_backlink_and_detox", [py, "engines/toxic_backlink_and_detox.py", "--config", str(cfg), "--csv", str(bl), "--output-dir", str(artifacts / "detox")], kit)
        run_step("cid_converter", [py, "cid_converter.py", "--hex", "0x80c123456789abcd"], kit)

        print("7/22 Running client_manager.py + agency_dashboard.py (Tier A + White-Label)...")
        run_step("client_init", [py, "client_manager.py", "init", "acme", "--brand", "Acme Cloud", "--domain", "https://acme-cloud.example", "--retainer-usd", "4500", "--tier", "white_label"], kit)
        run_step("client_audit", [py, "client_manager.py", "audit", "acme", "--repo-root", str(workspace)], kit)
        _, port_out, _ = run_step("client_portfolio", [py, "client_manager.py", "portfolio", "--json"], kit)
        assert json.loads(port_out)["total_mrr_usd"] == 4500.0
        dash_std = artifacts / "dash_std.html"
        dash_wl = artifacts / "dash_wl.html"
        run_step("dash_std", [py, "agency_dashboard.py", "--audit-json", str(audit_json), "--config", str(cfg), "--agency-name", "Northstar", "--out", str(dash_std)], kit)
        run_step("dash_wl", [py, "agency_dashboard.py", "--audit-json", str(audit_json), "--config", str(wl_cfg), "--agency-name", "Northstar", "--out", str(dash_wl)], kit)
        assert "elesium.online" in dash_std.read_text(encoding="utf-8")
        assert "elesium.online" not in dash_wl.read_text(encoding="utf-8")

        print("8/22 Running live_site_crawler.py against local HTTP test server...")
        test_live_crawler_local(kit, workspace)

        print("9/22 Running schema_factory.py (v30.1 builder + May 2026 FAQPage retirement check)...")
        _, built_schema, _ = run_step("schema_build", [py, "engines/schema_factory.py", "--build", "product_group", "--config", str(cfg)], kit)
        assert "DigitalProductPassport" in built_schema
        bad_schema_dir = artifacts / "schema_test"
        bad_schema_dir.mkdir(exist_ok=True)
        (bad_schema_dir / "faq.html").write_text('<html><head><script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[]}</script></head><body></body></html>', encoding="utf-8")
        _, lint_out, _ = run_step("schema_lint", [py, "engines/schema_factory.py", "--lint-dir", str(bad_schema_dir), "--json"], kit)
        assert "May 7, 2026" in lint_out

        print("10/22 Running sitemap_and_robots_architect.py (Content-Signal, OAI-AdsBot, llms.txt v2.1, WebMCP)...")
        disc_dir = artifacts / "discovery"
        run_step("discovery", [py, "engines/sitemap_and_robots_architect.py", "--config", str(cfg), "--ai-train", "disallow", "--out-dir", str(disc_dir), "--json"], kit)
        robots_txt = (disc_dir / "robots.txt").read_text(encoding="utf-8")
        assert "OAI-AdsBot" in robots_txt and "__usage_ai-training" in robots_txt and "Content-signal:" in robots_txt
        assert "Base URL:" in (disc_dir / "llms.txt").read_text(encoding="utf-8")
        assert (disc_dir / ".well-known" / "agent.json").exists() and (disc_dir / "webmcp_register_tools.js").exists()

        print("11/22 Running hreflang_and_international_engine.py (valid + en-UK error catch)...")
        run_step("hreflang_ok", [py, "engines/hreflang_and_international_engine.py", "--clusters", str(kit / "examples" / "sample_hreflang_clusters.json"), "--out-dir", str(artifacts / "intl"), "--strict", "--json"], kit)
        bad_hl = artifacts / "bad_hl.json"
        bad_hl.write_text(json.dumps({"clusters": [{"cluster_id": "bad", "alternates": {"en-UK": "https://acme.example/uk/"}}]}), encoding="utf-8")
        run_step("hreflang_bad", [py, "engines/hreflang_and_international_engine.py", "--clusters", str(bad_hl), "--strict"], kit, expect_fail=True)

        print("12/22 Running redirect_migration_validator.py (5-platform export + loop catch)...")
        run_step("migrate_ok", [py, "engines/redirect_migration_validator.py", "--csv", str(kit / "examples" / "sample_migration_urls.csv"), "--domain", "https://acme-cloud.example", "--out-dir", str(artifacts / "mig"), "--strict", "--json"], kit)
        loop_csv = artifacts / "loop.csv"
        loop_csv.write_text("old_url,new_url,status\n/a,/b,301\n/b,/a,301\n", encoding="utf-8")
        run_step("migrate_loop", [py, "engines/redirect_migration_validator.py", "--csv", str(loop_csv), "--strict"], kit, expect_fail=True)

        print("13/22 Running content_decay_and_cannibalization.py...")
        g_prev, g_curr = artifacts / "g_prev.csv", artifacts / "g_curr.csv"
        g_prev.write_text("Top pages,Clicks,Impressions,CTR,Position\nhttps://acme.example/p1,120,2000,6%,4.2\n", encoding="utf-8")
        g_curr.write_text("Top pages,Clicks,Impressions,CTR,Position\nhttps://acme.example/p1,45,1800,2.5%,9.4\n", encoding="utf-8")
        _, d_out, _ = run_step("decay", [py, "engines/content_decay_and_cannibalization.py", "--prev-csv", str(g_prev), "--curr-csv", str(g_curr), "--html-dir", str(kit / "generated_pages"), "--json"], kit)
        assert len(json.loads(d_out)["content_decay"]) == 1

        print("14/22 Running rag_chunk_and_geo_probe.py...")
        _, rag_out, _ = run_step("rag_probe", [py, "engines/rag_chunk_and_geo_probe.py", "--config", str(cfg), "--html-dir", str(kit / "generated_pages"), "--json"], kit)
        assert json.loads(rag_out)["bm25_citation_probe"]["queries_tested"] == 4

        print("15/22 Running paid_media_architect.py + tracking_and_analytics_auditor.py...")
        _, paid_out, _ = run_step("paid_media", [py, "engines/paid_media_architect.py", "--campaign", str(kit / "examples" / "sample_paid_campaign.json"), "--out-dir", str(artifacts / "paid"), "--json"], kit)
        assert json.loads(paid_out)["google_rsa_audits"][0]["status"] == "PASS"
        _, trk_out, _ = run_step("tracking_audit", [py, "engines/tracking_and_analytics_auditor.py", "--gtm-json", str(kit / "examples" / "sample_gtm_container.json"), "--json"], kit)
        assert json.loads(trk_out)["score_100"] >= 85

        print("16/22 Running cro_and_landing_auditor.py (CRO + A/B + SRM + sample size)...")
        _, cro_out, _ = run_step("cro_audit", [py, "engines/cro_and_landing_auditor.py", "--html", str(workspace / "index.html"), "--ab", "--c-vis", "5000", "--c-conv", "120", "--t-vis", "5000", "--t-conv", "170", "--sample-size", "--baseline", "0.03", "--mde", "0.20", "--json"], kit)
        cro_data = json.loads(cro_out)
        assert cro_data["cro_audit"]["score_100"] >= 80 and cro_data["ab_test"]["verdict"] == "SHIP_TREATMENT"
        _, srm_out, _ = run_step("cro_srm", [py, "engines/cro_and_landing_auditor.py", "--ab", "--c-vis", "5400", "--c-conv", "120", "--t-vis", "4600", "--t-conv", "160", "--json"], kit)
        assert json.loads(srm_out)["ab_test"]["srm_detected_invalid_split"] is True

        print("17/22 Running briefs, repurposer, email, proposal/valuation, snapshot diff & CI templates...")
        run_step("briefs", [py, "engines/content_brief_and_calendar.py", "--config", str(cfg), "--weeks", "4", "--per-week", "2", "--out-dir", str(artifacts / "briefs"), "--json"], kit)
        src_art = artifacts / "pillar.md"
        src_art.write_text("# Kubernetes Cost Control Guide\n\n## Rightsize Idle Nodes Before Scaling\n## Run Read-Only Shadow Mode First\n- Cut waste with automated bin-packing\n- Keep rollback SLO under 30 seconds\n", encoding="utf-8")
        _, rep_out, _ = run_step("repurpose", [py, "engines/multi_channel_repurposer.py", "--input", str(src_art), "--brand", "Acme Cloud", "--url", "https://acme-cloud.example/guides/k8s/", "--out-dir", str(artifacts / "repurpose"), "--json"], kit)
        assert json.loads(rep_out)["channels_generated"] == 7
        _, em_out, _ = run_step("email", [py, "engines/lifecycle_email_and_outreach_builder.py", "--brand", "Acme Cloud", "--domain", "acme-cloud.example", "--out-dir", str(artifacts / "email"), "--audit-dns", "--spf", "v=spf1 include:_spf.google.com ~all", "--dmarc", "v=DMARC1; p=quarantine;", "--dkim-present", "--one-click-unsub", "--complaint-rate", "0.05", "--bounce-rate", "0.4", "--json"], kit)
        assert json.loads(em_out)["deliverability_audit"]["status"] == "COMPLIANT"
        _, prop_out, _ = run_step("proposal", [py, "engines/agency_proposal_and_roi_forecaster.py", "--brand", "Acme Cloud", "--valuation", "--out-sow", str(artifacts / "sow.md"), "--json"], kit)
        assert json.loads(prop_out)["exit_valuation"]["score_out_of_12"] >= 8
        after_json = artifacts / "after.json"
        after_data = json.loads(audit_json.read_text(encoding="utf-8"))
        after_data["overall_score"] = after_data["overall_score"] + 18
        after_data["dimensions"][0]["score"] = min(10, after_data["dimensions"][0]["score"] + 3)
        after_json.write_text(json.dumps(after_data, indent=2), encoding="utf-8")
        run_step("snapshot_diff", [py, "engines/before_after_snapshot.py", "--before", str(audit_json), "--after", str(after_json), "--out-md", str(artifacts / "delta.md"), "--json"], kit)
        run_step("ci_templates", [py, "engines/ci_cd_templates.py", "--out-dir", str(artifacts / "ci"), "--json"], kit)

        print("18/22 Running Rank & Rent DLA engines (Kill Score, 4 Presets, PPL Offers, Paid CAC, Title Cloud, EMD Anchors, AI-Cited DTB vs PPL)...")
        rr_dir = artifacts / "rr"
        _, rr_out, _ = run_step("rank_rent_scorer", [py, "factory.py", "rank-rent", "--candidates", str(kit / "examples" / "sample_rank_rent_niches.json"), "--preset", "organization_opps", "--ppl-offers", str(kit / "examples" / "sample_ppl_offers.json"), "--out-dir", str(rr_dir), "--json"], kit)
        rr_data = json.loads(rr_out)
        rec_title = rr_data["title_cloud"]["recommended_title"].lower()
        assert "near me" not in rec_title and "jobs" not in rec_title, f"Noise leaked into title: {rec_title}"
        assert rr_data["scored_candidates"][0]["est_paid_cac_usd"] > 0
        assert rr_data["preset_applied"]["id"] == "organization_opps"
        assert rr_data["ppl_offers"][0]["whole_city_covered"] is True
        assert rr_data["ppl_offers"][-1]["whole_city_covered"] is False
        assert (rr_dir / "rank_rent_scores.md").exists() and (rr_dir / "ppl_offer_scores.md").exists()
        _, anc_bad, _ = run_step("rank_rent_anchor_bad", [py, "engines/rank_rent_niche_scorer.py", "--check-anchors", "--domain", "austinplumbing.com", "--keyword", "plumbing austin", "--anchors", "plumbing austin,plumbing austin,plumbing austin,plumbing austin,click here", "--json"], kit)
        assert json.loads(anc_bad)["anchor_audit"]["status"] == "OVER_ANCHOR_RISK"
        _, anc_ok, _ = run_step("rank_rent_anchor_ok", [py, "engines/rank_rent_niche_scorer.py", "--check-anchors", "--domain", "austinplumbing.com", "--keyword", "plumbing austin", "--anchors", "plumbing austin,licensed plumber austin,drain repair tx,https://austinplumbing.com,click here", "--json"], kit)
        assert json.loads(anc_ok)["anchor_audit"]["status"] == "SAFE"

        dtb_dir = artifacts / "dla_dtb"
        _, dtb_out, _ = run_step("dla_dtb", [py, "factory.py", "dla-site", "--spec", str(kit / "examples" / "sample_rank_rent_site.json"), "--out-dir", str(dtb_dir), "--json"], kit)
        assert json.loads(dtb_out)["has_forms"] is True and json.loads(dtb_out)["has_sms_widget"] is True
        dtb_html = (dtb_dir / "index.html").read_text(encoding="utf-8")
        assert "<form" in dtb_html and "tel:" in dtb_html and "sms:" in dtb_html and "data-rag-chunk" in dtb_html
        assert "maps.google.com/maps" in dtb_html and "FAQPage" not in dtb_html and "elesium.online" in dtb_html
        assert ">Home<" not in dtb_html.split("</header>")[0]
        assert (dtb_dir / "sitemap.xml").exists() and (dtb_dir / "llms.txt").exists() and (dtb_dir / "llms-full.txt").exists()
        assert (dtb_dir / ".well-known" / "agent.json").exists()
        dtb_robots = (dtb_dir / "robots.txt").read_text(encoding="utf-8")
        assert "Content-signal:" in dtb_robots and "OAI-SearchBot" in dtb_robots and "OAI-AdsBot" in dtb_robots

        ppl_spec = artifacts / "ppl_spec.json"
        ppl_data = json.loads((kit / "examples" / "sample_rank_rent_site.json").read_text(encoding="utf-8"))
        ppl_data["strategy"] = "PPL"
        ppl_data["attribution_mode"] = "white_label"
        ppl_spec.write_text(json.dumps(ppl_data, indent=2), encoding="utf-8")
        ppl_dir = artifacts / "dla_ppl"
        _, ppl_out, _ = run_step("dla_ppl", [py, "factory.py", "dla-site", "--spec", str(ppl_spec), "--out-dir", str(ppl_dir), "--json"], kit)
        assert json.loads(ppl_out)["has_forms"] is False and json.loads(ppl_out)["has_sms_widget"] is False
        ppl_html = (ppl_dir / "index.html").read_text(encoding="utf-8")
        assert "<form" not in ppl_html and "sms:" not in ppl_html and "dispatch@austinplumbingexperts.example" not in ppl_html
        assert "elesium.online" not in ppl_html and "independent local service providers" in ppl_html and "tel:" in ppl_html
        assert "elesium.online" not in (ppl_dir / "llms.txt").read_text(encoding="utf-8")
        assert "elesium.online" not in (ppl_dir / "llms-full.txt").read_text(encoding="utf-8")
        assert "elesium.online" not in (ppl_dir / ".well-known" / "agent.json").read_text(encoding="utf-8")

        print("19/22 Running ai_seo_cluster_planner.py (Geo-Intent Filter, INURL+INTITLE, Depth Sizing, Site Plan)...")
        cl_dir = artifacts / "cluster_plan"
        _, cl_out, _ = run_step("cluster_planner", [py, "factory.py", "cluster", "--input", str(kit / "examples" / "sample_competitor_keywords.csv"), "--city", "Austin, TX", "--niche", "plumbing", "--primary-keyword", "plumbing company austin", "--brand", "Austin Plumbing Experts", "--domain", "https://austinplumbingexperts.example", "--phone", "+1-512-555-0199", "--strategy", "DTB", "--out-dir", str(cl_dir), "--json"], kit)
        cl_data = json.loads(cl_out)
        excluded_kws = {e["keyword"] for e in cl_data["excluded_unassigned_tray"]}
        assert "emergency plumber near me" in excluded_kws and "plumber jobs austin" in excluded_kws and "how to unclog a drain" in excluded_kws
        sub_slugs = {s["slug"] for s in cl_data["subpage_clusters"]}
        assert "plumber" not in sub_slugs, f"Head synonym 'plumber' cannibalized homepage: {sub_slugs}"
        assert "heater-water" not in sub_slugs and "cleaning-drain" not in sub_slugs and "leak-slab" not in sub_slugs, f"Reversed alphabetical slugs detected: {sub_slugs}"
        assert "water-heater-repair" in sub_slugs and "drain-cleaning" in sub_slugs and "slab-leak-repair" in sub_slugs, f"Expected natural English slugs, got: {sub_slugs}"
        assert cl_data["home_cluster"]["best_inurl_ratio"] > 0 and cl_data["home_cluster"]["recommended_word_count"] >= 450
        assert len(cl_data["cannibalization_conflicts"]) == 0
        assert (cl_dir / "site_plan.json").exists() and (cl_dir / "cluster_report.md").exists()

        print("20/22 Running lead_gen_diagnostics.py (Backward Funnel, Double-CVR, Dual-Line Rank, Redacted Link Log)...")
        diag_dir = artifacts / "lead_diag"
        _, diag_out, _ = run_step("lead_diag", [py, "factory.py", "lead-diag", "--input", str(kit / "examples" / "sample_lead_diagnostics.json"), "--out-dir", str(diag_dir), "--json"], kit)
        diag_data = json.loads(diag_out)
        assert diag_data["funnel"]["cvr_pct"] == 6.25
        assert diag_data["funnel"]["double_cvr_leverage"]["doubled_cvr_leads_at_same_traffic"] == 30
        assert diag_data["dual_rank"]["status"] == "CONFIRMED_TRUSTED"
        assert diag_data["link_impacts"]["avg_rank_delta"] == 4.5
        safe_link_md = (diag_dir / "client_safe_link_report.md").read_text(encoding="utf-8")
        assert "private-partner-network.internal" not in safe_link_md and "placement-881" not in safe_link_md

        print("21/22 Running one-command factory.py ai-seo-kit (CSV -> clusters -> site -> schema + --strict anti-slop)...")
        kit_out_dir = artifacts / "one_cmd_kit"
        run_step("ai_seo_kit", [py, "factory.py", "ai-seo-kit", "--input", str(kit / "examples" / "sample_competitor_keywords.csv"), "--city", "Austin, TX", "--niche", "plumbing", "--primary-keyword", "plumbing company austin", "--brand", "Austin Plumbing Experts", "--domain", "https://austinplumbingexperts.example", "--phone", "+1-512-555-0199", "--strategy", "DTB", "--out-dir", str(kit_out_dir)], kit)
        built_home = (kit_out_dir / "site" / "index.html").read_text(encoding="utf-8")
        assert "Focused coverage targeting" not in built_home and "Replace placeholder imagery" not in built_home and "/mo)" not in built_home
        assert "dispatch@example.local" not in built_home and (kit_out_dir / "site" / "LAUNCH_NOTES.md").exists()
        assert (kit_out_dir / "site" / "index.html").exists() and (kit_out_dir / "plan" / "site_plan.json").exists()

        print("22/22 Verifying native MCP stdio JSON-RPC 2.0 server (14 tools) + all 10 calculators...")
        test_mcp_stdio(kit)
        calcs = sorted((kit / "calculators").glob("*.html"))
        assert len(calcs) == 10, f"Expected 10 calculators, found {len(calcs)}"
        for c in calcs:
            body = c.read_text(encoding="utf-8")
            assert "<script>" in body and "viewport" in body, f"Calculator invalid: {c.name}"

    print("\nALL 22 V3.2 VERIFICATION GATES PASSED (0 SLOP, 0 SCHEMA ERRORS, 0 LEAKS, AI-SEO-KIT OK, MCP 14 OK, 10 CALCULATORS OK).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
