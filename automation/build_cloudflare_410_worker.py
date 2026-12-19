#!/usr/bin/env python3
"""
Syncs all pruned slugs from automation/pruned_solution_slugs.json into
cloudflare/worker-edge-seo.js so Cloudflare returns real HTTP 410 Gone
at the edge (GitHub Pages ignores frontend/public/_redirects).
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRUNED_JSON = ROOT / "automation" / "pruned_solution_slugs.json"
WORKER_JS = ROOT / "cloudflare" / "worker-edge-seo.js"


def main():
    slugs = json.loads(PRUNED_JSON.read_text(encoding="utf-8"))
    slug_set = sorted(set(s.strip().strip("/") for s in slugs if s and s.strip()) | {
        "enterprise-agent-snn-neuromorphic-simulator",
    })
    array_body = ",\n".join(f'  {json.dumps(s)}' for s in slug_set)
    replacement = f"const RETIRED_SLUGS = new Set([\n{array_body},\n]);"

    src = WORKER_JS.read_text(encoding="utf-8")
    updated, n = re.subn(
        r"const RETIRED_SLUGS = new Set\(\[[\s\S]*?\]\);",
        replacement,
        src,
        count=1,
    )
    if n != 1:
        raise RuntimeError("Could not locate RETIRED_SLUGS block in worker-edge-seo.js")
    WORKER_JS.write_text(updated, encoding="utf-8")
    print(f"Synced {len(slug_set)} retired slugs into {WORKER_JS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
