#!/usr/bin/env python3
"""
before_after_snapshot.py - Immutable Baseline Snapshot & Delta Proof Engine (v3.0)

Compares two `audit_scorecard.py --format json` snapshots (`baseline` vs `current`)
to produce undeniable client-retention & QBR proof showing exactly which dimensions
improved, stayed flat, or regressed.

Usage:
  python3 engines/before_after_snapshot.py --before baseline.json --after current.json --out-md delta_report.md --json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def compute_delta(before: Dict[str, Any], after: Dict[str, Any]) -> Dict[str, Any]:
    b_dims = {d["id"]: d for d in before.get("dimensions", [])}
    a_dims = {d["id"]: d for d in after.get("dimensions", [])}
    rows: List[Dict[str, Any]] = []
    improved = 0
    regressed = 0
    for dim_id in sorted(set(b_dims) | set(a_dims)):
        bd = b_dims.get(dim_id, {})
        ad = a_dims.get(dim_id, {})
        bs = float(bd.get("score", 0))
        as_ = float(ad.get("score", 0))
        delta = round(as_ - bs, 2)
        if delta > 0:
            improved += 1
        elif delta < 0:
            regressed += 1
        rows.append(
            {
                "id": dim_id,
                "name": ad.get("name") or bd.get("name") or f"Dim {dim_id}",
                "before": bs,
                "after": as_,
                "delta": delta,
                "status": "UP" if delta > 0 else ("DOWN" if delta < 0 else "FLAT"),
            }
        )

    b_tot = float(before.get("overall_score", 0))
    a_tot = float(after.get("overall_score", 0))
    return {
        "domain": after.get("meta", {}).get("domain") or before.get("meta", {}).get("domain") or "(unspecified)",
        "before_total_120": b_tot,
        "after_total_120": a_tot,
        "total_delta": round(a_tot - b_tot, 2),
        "pct_lift": round(((a_tot - b_tot) / max(b_tot, 1.0)) * 100.0, 1),
        "dimensions_improved": improved,
        "dimensions_regressed": regressed,
        "rows": rows,
    }


def render_delta_md(delta: Dict[str, Any]) -> str:
    sign = "+" if delta["total_delta"] >= 0 else ""
    lines = [
        f"# Before vs. After SEO & GEO Progress Report: {delta['domain']}",
        "",
        f"- **Baseline Score:** `{delta['before_total_120']}/120`",
        f"- **Current Score:** **`{delta['after_total_120']}/120`** (**{sign}{delta['total_delta']} pts** / {sign}{delta['pct_lift']}%)",
        f"- **Dimensions Improved:** {delta['dimensions_improved']} | **Regressed:** {delta['dimensions_regressed']}",
        "",
        "| # | Dimension | Before | After | Delta | Status |",
        "|---|---|---:|---:|---:|---|",
    ]
    for r in delta["rows"]:
        rs = "+" if r["delta"] > 0 else ""
        lines.append(f"| {r['id']} | **{r['name']}** | {r['before']:.1f}/10 | {r['after']:.1f}/10 | {rs}{r['delta']:.1f} | `{r['status']}` |")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Before/After Audit Snapshot Delta Engine")
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--out-md", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    delta = compute_delta(
        json.loads(args.before.read_text(encoding="utf-8")),
        json.loads(args.after.read_text(encoding="utf-8")),
    )
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(render_delta_md(delta), encoding="utf-8")

    if args.json:
        print(json.dumps(delta, indent=2))
    else:
        sign = "+" if delta["total_delta"] >= 0 else ""
        print(f"[DELTA] {delta['before_total_120']} -> {delta['after_total_120']} ({sign}{delta['total_delta']} pts | {delta['dimensions_improved']} improved, {delta['dimensions_regressed']} regressed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
