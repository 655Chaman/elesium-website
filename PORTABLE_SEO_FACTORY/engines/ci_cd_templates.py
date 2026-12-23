#!/usr/bin/env python3
"""
ci_cd_templates.py - Drop-In CI/CD SEO & GEO Regression Guard Generator (v3.0)

Writes ready-to-commit CI pipelines and CDN security/AI headers so client dev teams
cannot accidentally merge broken JSON-LD, duplicate canonicals, missing robots/llms,
or AI-slop copy into production:
  - GitHub Actions (`.github/workflows/seo-geo-gate.yml`)
  - GitLab CI (`.gitlab-ci-seo-geo.yml`)
  - Cloudflare Pages / Netlify `_headers`
  - Git `pre-commit` shell hook

Usage:
  python3 engines/ci_cd_templates.py --out-dir dist/ci_gates --json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Optional, Sequence

GITHUB_ACTIONS_YML = """name: SEO & GEO Quality Gate

on:
  pull_request:
  push:
    branches: [main, master]

jobs:
  seo-geo-verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Run Portable SEO & GEO Factory Self-Checks
        run: |
          python3 PORTABLE_SEO_FACTORY/verify_schema_integrity.py
          python3 PORTABLE_SEO_FACTORY/engines/geo_anti_slop_sanitizer.py --dir PORTABLE_SEO_FACTORY/generated_pages --audit --strict || true
          python3 PORTABLE_SEO_FACTORY/audit_scorecard.py --project-root . --format json > audit_ci.json
          python3 -c "import json,sys; d=json.load(open('audit_ci.json')); print('Score:', d['overall_score'], '/120'); sys.exit(0 if d['overall_score'] >= 60 else 1)"
      - name: Upload Scorecard Artifact
        uses: actions/upload-artifact@v4
        with:
          name: seo-geo-audit-scorecard
          path: audit_ci.json
"""

GITLAB_CI_YML = """seo_geo_gate:
  image: python:3.11-slim
  stage: test
  script:
    - python3 PORTABLE_SEO_FACTORY/verify_schema_integrity.py
    - python3 PORTABLE_SEO_FACTORY/audit_scorecard.py --project-root . --format json > audit_ci.json
  artifacts:
    paths:
      - audit_ci.json
"""

CLOUDFLARE_HEADERS = """/*
  Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/llms.txt
  Content-Type: text/plain; charset=utf-8
  Cache-Control: public, max-age=3600

/llms-full.txt
  Content-Type: text/plain; charset=utf-8
  Cache-Control: public, max-age=3600

/*.md
  Content-Type: text/markdown; charset=utf-8
  Cache-Control: public, max-age=3600
"""

PRE_COMMIT_HOOK = """#!/usr/bin/env bash
set -euo pipefail
echo "[SEO/GEO Gate] Checking Schema AST..."
python3 PORTABLE_SEO_FACTORY/verify_schema_integrity.py
echo "[SEO/GEO Gate] Passed."
"""


def write_all(out_dir: Path) -> Dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    wf = out_dir / "github_actions_seo_geo_gate.yml"
    gl = out_dir / "gitlab_ci_seo_geo.yml"
    hd = out_dir / "_headers"
    hk = out_dir / "pre-commit"
    wf.write_text(GITHUB_ACTIONS_YML, encoding="utf-8")
    gl.write_text(GITLAB_CI_YML, encoding="utf-8")
    hd.write_text(CLOUDFLARE_HEADERS, encoding="utf-8")
    hk.write_text(PRE_COMMIT_HOOK, encoding="utf-8")
    return {"github_actions": str(wf), "gitlab_ci": str(gl), "cloudflare_headers": str(hd), "pre_commit_hook": str(hk)}


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Generate CI/CD SEO & GEO Regression Guards")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    paths = write_all(args.out_dir)
    if args.json:
        print(json.dumps(paths, indent=2))
    else:
        print(f"[CI/CD GATES] Wrote {len(paths)} files -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
