#!/usr/bin/env python3
"""
package_release.py - Clean Commercial Release Packager for PORTABLE_SEO_FACTORY

Builds a clean, versioned commercial `.zip` archive of `PORTABLE_SEO_FACTORY/`,
stripping OS noise (.DS_Store), Python bytecode (__pycache__, *.pyc), and any
ephemeral test/workspace files (root project_config.json, keywords_queue.json,
generated_pages/*.html, dist/, generated_reports/), while preserving `.gitkeep`
and all `examples/` + `playbooks/` + `engines/` + `templates/` assets.

Optionally verifies the built archive (`--verify`) by unzipping it into an
isolated temporary directory and executing `self_test.py` end-to-end.
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parent
DEFAULT_VERSION = "v3.2.0"

EXCLUDED_DIRS = {"__pycache__", ".pytest_cache", ".git", "dist", "generated_reports", "clients", "snapshots"}
EXCLUDED_ROOT_FILES = {
    "project_config.json",
    "keywords_queue.json",
    "internal_links.json",
    "cwv_audit_report.json",
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
    "llms-full.txt",
    "sitemap_solutions.xml",
    "BRUTAL_SEO_GEO_SCORECARD.md",
    "BRUTAL_SEO_GEO_SCORECARD.json",
}


def should_include(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    parts = rel.parts
    if path.name == ".DS_Store" or path.suffix == ".pyc":
        return False
    if any(p in EXCLUDED_DIRS for p in parts):
        return False
    if len(parts) == 1 and path.name in EXCLUDED_ROOT_FILES:
        return False
    if len(parts) >= 2 and parts[0] == "generated_pages" and path.name != ".gitkeep":
        return False
    return True


def collect_files() -> List[Path]:
    return sorted(p for p in ROOT.rglob("*") if p.is_file() and should_include(p))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_zip_archive(zip_path: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="verify_release_zip_") as tmp:
        extract_dir = Path(tmp)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)
        extracted_kit = extract_dir / "PORTABLE_SEO_FACTORY"
        assert (extracted_kit / "self_test.py").exists(), "Missing self_test.py inside release archive"
        print(f"[+] Extracted zip to {extracted_kit}; running full self_test.py...")
        proc = subprocess.run([sys.executable, str(extracted_kit / "self_test.py")], cwd=str(extracted_kit), check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"self_test.py failed inside extracted zip (exit {proc.returncode})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Package PORTABLE_SEO_FACTORY into a clean commercial release zip.")
    parser.add_argument("--version", default=DEFAULT_VERSION, help="Release tag (default: v3.2.0)")
    parser.add_argument("--out", type=Path, default=None, help="Explicit output zip path")
    parser.add_argument("--dry-run", action="store_true", help="List included files without writing zip")
    parser.add_argument("--verify", action="store_true", help="Extract built zip to temp folder and run self_test.py")
    args = parser.parse_args()

    files = collect_files()
    out_zip = args.out or (ROOT / "dist" / f"PORTABLE_SEO_FACTORY_{args.version}.zip")

    if args.dry_run:
        print(f"DRY RUN — {len(files)} files would be packaged into {out_zip}:")
        for f in files:
            print(f"  PORTABLE_SEO_FACTORY/{f.relative_to(ROOT).as_posix()}")
        return 0

    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for f in files:
            arcname = f"PORTABLE_SEO_FACTORY/{f.relative_to(ROOT).as_posix()}"
            zf.write(f, arcname)

    size_kb = out_zip.stat().st_size / 1024.0
    digest = sha256_file(out_zip)
    print("=" * 72)
    print(f"  PACKAGED : {out_zip}")
    print(f"  FILES    : {len(files)}")
    print(f"  SIZE     : {size_kb:.1f} KB")
    print(f"  SHA-256  : {digest}")
    print("=" * 72)

    if args.verify:
        verify_zip_archive(out_zip)
        print("[VERIFIED] Archive extracted and passed full self_test.py cleanly.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
