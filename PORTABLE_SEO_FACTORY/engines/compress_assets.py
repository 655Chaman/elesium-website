#!/usr/bin/env python3
"""Parallel Static Asset Pre-Compressor (.gz and .br).

Generates gzip (level 9) and optional Brotli (quality 9, when the 'brotli'
package is installed) pre-compressed sidecar assets across any --dist-dir
using ProcessPoolExecutor. Completely brand-agnostic.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    import brotli  # type: ignore

    HAS_BROTLI = True
except ImportError:
    HAS_BROTLI = False

DEFAULT_EXTENSIONS = {".html", ".css", ".js", ".svg", ".json", ".xml", ".txt", ".ttl", ".nt"}
DEFAULT_MIN_SIZE_BYTES = 256


def compress_single_file(file_path_str: str) -> Tuple[int, int, int]:
    """Compresses one asset to .gz (and .br when brotli is installed)."""
    path = Path(file_path_str)
    raw_data = path.read_bytes()
    raw_len = len(raw_data)
    fname = path.name

    gz_data = gzip.compress(raw_data, compresslevel=9)
    path.with_name(f"{fname}.gz").write_bytes(gz_data)
    gz_len = len(gz_data)

    br_len = 0
    if HAS_BROTLI:
        text_exts = {".html", ".css", ".js", ".svg", ".xml", ".txt", ".json", ".ttl", ".nt"}
        mode = brotli.MODE_TEXT if path.suffix.lower() in text_exts else brotli.MODE_GENERIC
        br_data = brotli.compress(raw_data, quality=9, mode=mode)
        path.with_name(f"{fname}.br").write_bytes(br_data)
        br_len = len(br_data)

    return raw_len, gz_len, br_len


def compress_directory(
    dist_dir: Path,
    extensions: Sequence[str] = tuple(sorted(DEFAULT_EXTENSIONS)),
    min_size_bytes: int = DEFAULT_MIN_SIZE_BYTES,
    workers: Optional[int] = None,
) -> Dict[str, Any]:
    """Runs parallel .gz/.br compression across all matching files under dist_dir."""
    if not dist_dir.exists() or not dist_dir.is_dir():
        raise FileNotFoundError(f"Distribution directory does not exist: {dist_dir}")

    ext_set = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in extensions}
    targets: List[str] = []

    for root, _, files in os.walk(dist_dir):
        for fname in files:
            path = Path(root) / fname
            if fname.endswith(".gz") or fname.endswith(".br"):
                continue
            if path.suffix.lower() in ext_set:
                try:
                    if path.stat().st_size >= min_size_bytes:
                        targets.append(str(path))
                except OSError:
                    continue

    start_time = time.time()
    total_raw = 0
    total_gz = 0
    total_br = 0

    if targets:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            for raw_len, gz_len, br_len in executor.map(compress_single_file, targets, chunksize=50):
                total_raw += raw_len
                total_gz += gz_len
                total_br += br_len

    elapsed = round(time.time() - start_time, 3)
    gz_reduction = round((1.0 - total_gz / max(1, total_raw)) * 100.0, 2) if targets else 0.0
    br_reduction = round((1.0 - total_br / max(1, total_raw)) * 100.0, 2) if (targets and HAS_BROTLI) else 0.0

    return {
        "dist_dir": str(dist_dir),
        "brotli_enabled": HAS_BROTLI,
        "files_compressed": len(targets),
        "elapsed_seconds": elapsed,
        "raw_bytes": total_raw,
        "gzip_bytes": total_gz,
        "gzip_reduction_pct": gz_reduction,
        "brotli_bytes": total_br if HAS_BROTLI else None,
        "brotli_reduction_pct": br_reduction if HAS_BROTLI else None,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Parallel .gz/.br Static Asset Pre-Compressor"
    )
    parser.add_argument("--dist-dir", type=str, required=True, help="Target build/dist directory to pre-compress")
    parser.add_argument(
        "--extensions",
        type=str,
        default=",".join(sorted(DEFAULT_EXTENSIONS)),
        help="Comma-separated extensions to compress",
    )
    parser.add_argument(
        "--min-size",
        type=int,
        default=DEFAULT_MIN_SIZE_BYTES,
        help=f"Minimum file size in bytes (default: {DEFAULT_MIN_SIZE_BYTES})",
    )
    parser.add_argument("--workers", type=int, default=None, help="Worker process count")
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args(argv)

    dist_dir = Path(args.dist_dir).resolve()
    exts = [e.strip() for e in args.extensions.split(",") if e.strip()]

    try:
        report = compress_directory(
            dist_dir=dist_dir,
            extensions=exts,
            min_size_bytes=args.min_size,
            workers=args.workers,
        )
    except FileNotFoundError as exc:
        print(f"[-] {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"[+] Compressed {report['files_compressed']} assets in {report['elapsed_seconds']}s | "
            f"Gzip reduction: {report['gzip_reduction_pct']}% | "
            f"Brotli: {report['brotli_reduction_pct']}%" if report["brotli_enabled"]
            else f"[+] Compressed {report['files_compressed']} assets in {report['elapsed_seconds']}s | Gzip reduction: {report['gzip_reduction_pct']}% (brotli package not installed)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
