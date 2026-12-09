#!/usr/bin/env python3
"""
auto_pilot.py — Master Autonomous CLI Orchestrator for Portable SEO Factory
Turnkey scanner, generator, 12-gate compliance auditor, scorecard runner, and IndexNow broadcaster.

Usage:
    python3 auto_pilot.py --all
    python3 auto_pilot.py --scan
    python3 auto_pilot.py --generate
    python3 auto_pilot.py --audit
    python3 auto_pilot.py --scorecard
    python3 auto_pilot.py --index
    python3 auto_pilot.py --all --dry-run
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import secrets
import sys
import time
import urllib.error
import urllib.request

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
WHITE = "\033[97m"

BASE_DIR = Path(__file__).parent.resolve()
DEFAULT_CONFIG = BASE_DIR / "project_config.json"
DEFAULT_QUEUE = BASE_DIR / "keywords_queue.json"
DEFAULT_PAGES_DIR = BASE_DIR / "generated_pages"


def print_banner():
    banner = f"""{CYAN}{BOLD}
╔══════════════════════════════════════════════════════════════════════════════╗
║   PORTABLE SEO & GEO FACTORY — AUTONOMOUS AUTO-PILOT v2.1                    ║
║   Codebase Scanner | Programmatic Generator | 12-Gate Auditor | IndexNow     ║
╚══════════════════════════════════════════════════════════════════════════════╝{RESET}"""
    print(banner)


def render_progress_bar(iteration, total, prefix="", suffix="", length=30, fill="█"):
    total = max(1, total)
    percent = f"{100 * (iteration / float(total)):.1f}"
    filled_length = int(length * iteration // total)
    bar = f"{GREEN}{fill * filled_length}{RESET}{DIM}{'-' * (length - filled_length)}{RESET}"
    sys.stdout.write(f"\r{BOLD}{prefix}{RESET} |{bar}| {CYAN}{percent}%{RESET} {suffix}")
    sys.stdout.flush()
    if iteration == total:
        sys.stdout.write("\n")


class AutoPilotOrchestrator:
    def __init__(self, config_path=None, target_dir=None, dry_run=False, verbose=False):
        self.config_path = Path(config_path).resolve() if config_path else DEFAULT_CONFIG
        self.target_dir = Path(target_dir).resolve() if target_dir else Path.cwd().resolve()
        self.dry_run = dry_run
        self.verbose = verbose
        self.config = {}
        self.load_config()

    def log(self, tag, message, color=WHITE):
        timestamp = time.strftime("%H:%M:%S")
        print(f"{DIM}[{timestamp}]{RESET} {color}{BOLD}[{tag}]{RESET} {message}")

    def load_config(self):
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    self.config = json.load(f)
            except Exception as e:
                self.log("WARN", f"Could not parse existing config: {e}", YELLOW)
                self.config = {}

    def _resolve_dist_dir(self) -> Path | None:
        dist_rel = str(self.config.get("dist_dir", "dist")).strip()
        if not dist_rel:
            return None
        for base in (self.target_dir, BASE_DIR, Path.cwd()):
            cand = (base / dist_rel).resolve()
            if cand.exists():
                return cand
        return None

    def scan_codebase(self):
        self.log("SCAN", f"Initiating codebase scan on: {CYAN}{self.target_dir}{RESET}", BLUE)

        existing_caps = (
            self.config.get("core_capabilities")
            or self.config.get("its_toasted_capabilities")
            or self.config.get("capabilities")
            or []
        )
        existing_personas = self.config.get("target_personas") or self.config.get("personas") or []
        existing_hubs = self.config.get("hub_categories") or []

        detected = dict(self.config)
        detected.setdefault("brand_name", "Acme Systems")
        detected.setdefault("legal_entity_name", f"{detected['brand_name']} Inc.")
        detected.setdefault("domain_url", "https://acme.example")
        detected.setdefault("tagline", "Automated Infrastructure & Enterprise Workflow Software")
        detected.setdefault("geo_focus", self.config.get("primary_geographic_market", "Global"))
        detected.setdefault("currency", "USD")
        detected.setdefault("primary_industry", "Enterprise B2B Software")
        detected["hub_categories"] = existing_hubs
        detected["target_personas"] = existing_personas
        detected["core_capabilities"] = existing_caps
        detected.setdefault("primary_cta", "Schedule Architecture Audit")
        detected.setdefault("conversion_route", "/audit/")
        detected.setdefault("frontend_framework", "nextjs")
        detected.setdefault("dist_dir", self.config.get("dist_dir", "dist"))
        detected.setdefault("expected_timeframe_months", 6)
        detected.setdefault("estimated_da", 20)
        detected.setdefault("attribution_enabled", True)
        if not detected.get("indexnow_key"):
            detected["indexnow_key"] = secrets.token_hex(16)

        # 1. Scan package.json in target_dir or target_dir/frontend
        pkg_paths = [self.target_dir / "package.json", self.target_dir / "frontend" / "package.json"]
        for pkg_p in pkg_paths:
            if pkg_p.exists():
                try:
                    data = json.loads(pkg_p.read_text(encoding="utf-8"))
                    pkg_name = data.get("name", "")
                    if pkg_name and not self.config.get("brand_name"):
                        detected["brand_name"] = pkg_name.replace("-", " ").title()
                    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
                    if "next" in deps:
                        detected["frontend_framework"] = "nextjs"
                        if not self.config.get("dist_dir"):
                            detected["dist_dir"] = "out"
                    elif "react" in deps:
                        detected["frontend_framework"] = "vite_react" if "vite" in deps else "react"
                        if not self.config.get("dist_dir"):
                            detected["dist_dir"] = "dist"
                    elif "astro" in deps:
                        detected["frontend_framework"] = "astro"
                    elif "vue" in deps:
                        detected["frontend_framework"] = "vue"
                    self.log("SCAN", f"Detected framework: {GREEN}{detected['frontend_framework']}{RESET} via {pkg_p.name}", GREEN)
                except Exception:
                    pass

        # 2. Scan README.md in target_dir for technical capabilities
        readme_paths = [self.target_dir / "README.md"]
        capabilities_found = []
        for r_path in readme_paths:
            if r_path.exists():
                try:
                    text = r_path.read_text(encoding="utf-8")
                    bullets = re.findall(r"^[*-]\s+\*\*?([^\*\n]+)\*\*?:?\s*(.*)$", text, re.MULTILINE)
                    for title, desc in bullets:
                        combined = f"{title.strip()}: {desc.strip()}".strip(": ")
                        if any(k in combined.lower() for k in ["sub-", "latency", "fsm", "deterministic", "zero-copy", "audit", "sla", "cache", "vpc"]):
                            capabilities_found.append(combined[:120])
                except Exception:
                    pass

        if capabilities_found and not detected["core_capabilities"]:
            detected["core_capabilities"] = capabilities_found[:5]
        elif not detected["core_capabilities"]:
            detected["core_capabilities"] = [
                "Deterministic finite-state workflow execution with automated checkpoint recovery",
                "Sub-200ms transaction ledger reconciliation and zero-copy streaming",
                "Private VPC deployment with zero external data egress",
                "Automated resource optimization and semantic request caching",
            ]

        if not detected["hub_categories"]:
            detected["hub_categories"] = [
                "Workflow Automation",
                "Data Integration",
                "Security & Compliance",
                "Cloud Infrastructure",
            ]

        if not detected["target_personas"]:
            detected["target_personas"] = [
                "Chief Technology Officers",
                "VP of Engineering",
                "Operations Directors",
                "Platform Engineering Leads",
            ]

        self.config = detected
        if not self.dry_run:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            self.log("SCAN", f"Saved configuration to: {GREEN}{self.config_path}{RESET}", GREEN)
        else:
            self.log("DRY-RUN", f"Simulated scan and configuration write to {self.config_path}", YELLOW)

        return self.config

    def run_generator(self):
        self.log("GENERATE", "Invoking Programmatic Generation Engine...", MAGENTA)
        gen_script = BASE_DIR / "generator_engine.py"
        if not gen_script.exists():
            self.log("ERROR", f"generator_engine.py not found at {gen_script}", RED)
            return False

        try:
            spec = importlib.util.spec_from_file_location("generator_engine", gen_script)
            gen_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(gen_mod)

            total_steps = 4
            render_progress_bar(1, total_steps, prefix="Generating Keyword Queue:", length=30)
            queue = gen_mod.generate_keyword_queue(self.config)
            if not self.dry_run:
                with open(DEFAULT_QUEUE, "w", encoding="utf-8") as f:
                    json.dump(queue, f, indent=2, ensure_ascii=False)

            render_progress_bar(2, total_steps, prefix="Building Answer Capsules:", length=30)
            render_progress_bar(3, total_steps, prefix="Writing HTML Solution Pages:", length=30)
            if not self.dry_run:
                gen_mod.build_static_pages(self.config, queue)
                gen_mod.build_sitemaps(self.config, queue)

            render_progress_bar(4, total_steps, prefix="Finalizing Manifests & Sitemaps:", length=30)
            self.log("GENERATE", f"Generated {GREEN}{len(queue)}{RESET} BOFU solution packages with Answer Capsules.", GREEN)
            return True
        except Exception as e:
            self.log("ERROR", f"Generation engine failed: {e}", RED)
            if self.verbose:
                import traceback
                traceback.print_exc()
            return False

    def run_compliance_audit(self):
        self.log("AUDIT", "Launching 12-Gate SEO & GEO Compliance Auditor...", CYAN)
        audit_script = BASE_DIR / "compliance_gatekeeper.py"
        if not audit_script.exists():
            self.log("ERROR", f"compliance_gatekeeper.py not found at {audit_script}", RED)
            return False

        try:
            if not DEFAULT_QUEUE.exists():
                self.log("WARN", "Keyword queue missing. Running generator first...", YELLOW)
                self.run_generator()

            solutions = json.loads(DEFAULT_QUEUE.read_text(encoding="utf-8"))
            spec = importlib.util.spec_from_file_location("compliance_gatekeeper", audit_script)
            audit_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(audit_mod)

            dist_dir = self._resolve_dist_dir()
            total = len(solutions)
            passed = 0
            failed = 0
            warnings_total = 0

            for idx, sol in enumerate(solutions, 1):
                is_ok, errs, warns = audit_mod.audit_solution(
                    sol,
                    self.config,
                    pages_dir=DEFAULT_PAGES_DIR,
                    dist_dir=dist_dir,
                )
                if is_ok:
                    passed += 1
                else:
                    failed += 1
                    if self.verbose:
                        for err in errs:
                            self.log("FAIL", f"{sol.get('slug')}: {err}", RED)
                warnings_total += len(warns)
                if idx % max(1, total // 10) == 0 or idx == total:
                    render_progress_bar(idx, total, prefix="Auditing Core Compliance:", length=30)

            pass_rate = (passed / total) * 100 if total > 0 else 0
            color = GREEN if pass_rate >= 95 else YELLOW if pass_rate >= 80 else RED
            self.log("AUDIT", f"Audit Complete: {color}{passed}/{total} Passed ({pass_rate:.1f}%){RESET} | Warnings: {warnings_total}", color)

            # Gate 10: Core Web Vitals & DOM Physics Sub-Audit
            cwv_script = BASE_DIR / "core_web_vitals_auditor.py"
            cwv_target = DEFAULT_PAGES_DIR if DEFAULT_PAGES_DIR.exists() else dist_dir
            if cwv_script.exists() and cwv_target and cwv_target.exists():
                try:
                    cwv_spec = importlib.util.spec_from_file_location("core_web_vitals_auditor", cwv_script)
                    cwv_mod = importlib.util.module_from_spec(cwv_spec)
                    cwv_spec.loader.exec_module(cwv_mod)
                    cwv_results = cwv_mod.CoreWebVitalsAuditor(cwv_target).run()
                    if cwv_results:
                        cwv_avg = sum(r.get("score", 0) for r in cwv_results) / len(cwv_results)
                        cwv_color = GREEN if cwv_avg >= 90 else YELLOW
                        self.log("AUDIT", f"Core Web Vitals Score: {cwv_color}{cwv_avg:.1f}/100{RESET}", cwv_color)
                except Exception as e:
                    self.log("WARN", f"Core Web Vitals audit note: {e}", YELLOW)

            # Gate 11: Graph Topology & Damped Semantic Mesh Sub-Audit
            mesh_script = BASE_DIR / "internal_link_mesh_optimizer.py"
            if mesh_script.exists() and DEFAULT_QUEUE.exists():
                try:
                    mesh_spec = importlib.util.spec_from_file_location("internal_link_mesh_optimizer", mesh_script)
                    mesh_mod = importlib.util.module_from_spec(mesh_spec)
                    mesh_spec.loader.exec_module(mesh_mod)
                    queue_items = json.loads(DEFAULT_QUEUE.read_text(encoding="utf-8"))
                    optimizer = mesh_mod.InternalLinkMeshOptimizer(
                        items=queue_items,
                        links_per_node=3,
                        brand_name=self.config.get("brand_name"),
                        domain_url=self.config.get("domain_url"),
                    )
                    opt_graph = optimizer.build_optimal_mesh()
                    orphans = [n for n in opt_graph.nodes if opt_graph.in_degree(n) < 2]
                    sinks = [n for n in opt_graph.nodes if opt_graph.out_degree(n) == 0]
                    gini = opt_graph.compute_gini_coefficient(list(opt_graph.compute_pagerank().values()))
                    if len(orphans) == 0 and len(sinks) == 0:
                        self.log("AUDIT", f"Topological Semantic Mesh: {GREEN}VERIFIED (0 Orphans, 0 Sinks, Gini {gini:.4f}){RESET}", GREEN)
                    else:
                        self.log("WARN", f"Topological Mesh Warning: {len(orphans)} orphans, {len(sinks)} sinks.", YELLOW)
                except Exception as e:
                    self.log("WARN", f"Graph topology audit note: {e}", YELLOW)

            # Gate 12: Zero-Defect Schema.org AST Gate
            schema_script = BASE_DIR / "verify_schema_integrity.py"
            schema_passed = True
            if schema_script.exists():
                try:
                    schema_spec = importlib.util.spec_from_file_location("verify_schema_integrity", schema_script)
                    schema_mod = importlib.util.module_from_spec(schema_spec)
                    schema_spec.loader.exec_module(schema_mod)
                    schema_passed = schema_mod.run_gatekeeper(
                        dist_dir=dist_dir,
                        pages_dir=DEFAULT_PAGES_DIR if DEFAULT_PAGES_DIR.exists() else None,
                        quiet=not self.verbose,
                    )
                    if schema_passed:
                        self.log("AUDIT", f"Gate 12 Schema.org AST Gate: {GREEN}VERIFIED{RESET}", GREEN)
                    else:
                        self.log("ERROR", f"Gate 12 Schema.org AST Gate: {RED}FAILED{RESET}", RED)
                        failed += 1
                except Exception as e:
                    self.log("ERROR", f"Gate 12 Schema audit failed: {e}", RED)
                    failed += 1

            return failed == 0 and schema_passed
        except Exception as e:
            self.log("ERROR", f"Compliance audit encountered an exception: {e}", RED)
            if self.verbose:
                import traceback
                traceback.print_exc()
            return False

    def run_scorecard(self):
        self.log("SCORECARD", "Checking for audit_scorecard.py...", CYAN)
        candidates = [
            BASE_DIR / "audit_scorecard.py",
            BASE_DIR / "engines" / "audit_scorecard.py",
        ]
        scorecard_script = next((p for p in candidates if p.exists()), None)
        if not scorecard_script:
            self.log("WARN", "audit_scorecard.py not found; skipping scorecard stage.", YELLOW)
            return True

        try:
            import subprocess
            cmd = [sys.executable, str(scorecard_script), "--project-root", str(self.target_dir)]
            domain = self.config.get("domain_url", "")
            if domain:
                cmd.extend(["--domain", str(domain)])
            res = subprocess.run(cmd, cwd=str(BASE_DIR))
            return res.returncode == 0
        except Exception as e:
            self.log("ERROR", f"Scorecard execution failed: {e}", RED)
            return False
        return True

    def run_indexnow_broadcast(self):
        self.log("INDEX", "Preparing IndexNow search engine broadcast...", MAGENTA)
        domain_url = str(self.config.get("domain_url", "")).strip().rstrip("/")
        key = str(self.config.get("indexnow_key", "")).strip()

        if not domain_url or not key:
            self.log("WARN", "Missing domain_url or indexnow_key in project_config.json. Skipping IndexNow broadcast.", YELLOW)
            return False

        host = domain_url.replace("https://", "").replace("http://", "").split("/")[0]
        urls = [f"{domain_url}/", f"{domain_url}/solutions/"]
        if DEFAULT_QUEUE.exists():
            try:
                queue = json.loads(DEFAULT_QUEUE.read_text(encoding="utf-8"))
                for item in queue:
                    slug = item.get("slug", "").strip("/")
                    if slug:
                        urls.append(f"{domain_url}/solutions/{slug}/")
            except Exception:
                pass

        self.log("INDEX", f"Prepared {CYAN}{len(urls)}{RESET} unique URLs for IndexNow.", BLUE)
        if self.dry_run:
            self.log("DRY-RUN", f"Simulated IndexNow broadcast of {len(urls)} URLs to https://api.indexnow.org/indexnow", YELLOW)
            return True

        payload = {
            "host": host,
            "key": key,
            "keyLocation": f"{domain_url}/{key}.txt",
            "urlList": urls,
        }
        req = urllib.request.Request(
            "https://api.indexnow.org/indexnow",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                self.log("INDEX", f"HTTP {resp.status} OK - Broadcast accepted.", GREEN)
                return True
        except urllib.error.HTTPError as e:
            self.log("INDEX", f"IndexNow API returned HTTP {e.code}: {e.reason}", YELLOW)
            return False
        except Exception as e:
            self.log("WARN", f"Network connection to IndexNow failed: {e}", YELLOW)
            return False

    def execute_all(self):
        start_time = time.time()
        self.log("AUTO-PILOT", "Starting Full Autonomous Pipeline Execution...", BOLD + CYAN)
        print("-" * 75)
        self.scan_codebase()
        print("-" * 75)
        self.run_generator()
        print("-" * 75)
        audit_ok = self.run_compliance_audit()
        print("-" * 75)
        self.run_scorecard()
        print("-" * 75)
        self.run_indexnow_broadcast()
        print("-" * 75)
        elapsed = round(time.time() - start_time, 2)
        self.print_executive_summary(elapsed, audit_ok)

    def print_executive_summary(self, elapsed_seconds, audit_ok=True):
        num_kw = 0
        if DEFAULT_QUEUE.exists():
            try:
                num_kw = len(json.loads(DEFAULT_QUEUE.read_text(encoding="utf-8")))
            except Exception:
                pass
        status_str = f"{GREEN}100% Passed{RESET}" if audit_ok else f"{YELLOW}Review Failures{RESET}"
        print(f"""
{GREEN}{BOLD}═══════════════════════════════════════════════════════════════════════════════
   AUTONOMOUS PIPELINE COMPLETED IN {elapsed_seconds}s
═══════════════════════════════════════════════════════════════════════════════{RESET}
  Brand Name:              {self.config.get('brand_name')}
  Domain URL:              {self.config.get('domain_url')}
  Total Solutions Created: {CYAN}{num_kw}{RESET} pages
  Answer Capsules Built:   {CYAN}{num_kw}{RESET} (40-50 words, AEO/GEO optimized)
  12-Gate Compliance:      {status_str}
  Next Telemetry Cycle:    Review GSC with `gsc_regex_analyzer.py`
{DIM}═══════════════════════════════════════════════════════════════════════════════{RESET}
""")


def main():
    parser = argparse.ArgumentParser(
        description="Master Autonomous CLI Orchestrator for Portable SEO Factory",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--all", action="store_true", help="Execute complete autonomous pipeline")
    parser.add_argument("--scan", action="store_true", help="Scan codebase and generate project configuration")
    parser.add_argument("--generate", action="store_true", help="Generate programmatic keywords and solution pages")
    parser.add_argument("--audit", action="store_true", help="Run 12-gate compliance audit")
    parser.add_argument("--scorecard", action="store_true", help="Run audit_scorecard.py if present")
    parser.add_argument("--index", action="store_true", help="Broadcast URLs to IndexNow API")
    parser.add_argument("--config", help="Custom path to project_config.json")
    parser.add_argument("--target-dir", help="Project root directory to scan (defaults to current working directory)")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without disk modifications or API calls")
    parser.add_argument("--verbose", action="store_true", help="Display verbose diagnostic traces")

    args = parser.parse_args()
    print_banner()

    if not (args.all or args.scan or args.generate or args.audit or args.scorecard or args.index):
        print(f"{YELLOW}No flag specified. Defaulting to full autonomous run: --all{RESET}\n")
        args.all = True

    pilot = AutoPilotOrchestrator(
        config_path=args.config,
        target_dir=args.target_dir,
        dry_run=args.dry_run,
        verbose=args.verbose,
    )

    if args.all:
        pilot.execute_all()
    else:
        if args.scan:
            pilot.scan_codebase()
        if args.generate:
            pilot.run_generator()
        if args.audit:
            pilot.run_compliance_audit()
        if args.scorecard:
            pilot.run_scorecard()
        if args.index:
            pilot.run_indexnow_broadcast()


if __name__ == "__main__":
    main()
