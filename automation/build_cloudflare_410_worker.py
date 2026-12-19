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
PRUNED_SIGNALS_JSON = ROOT / "automation" / "pruned_signal_slugs.json"
PRUNED_TOOLS_JSON = ROOT / "automation" / "pruned_tool_slugs.json"
WORKER_JS = ROOT / "cloudflare" / "worker-edge-seo.js"


def main():
    slugs = json.loads(PRUNED_JSON.read_text(encoding="utf-8"))
    sig_slugs = json.loads(PRUNED_SIGNALS_JSON.read_text(encoding="utf-8")) if PRUNED_SIGNALS_JSON.exists() else []
    tool_slugs = json.loads(PRUNED_TOOLS_JSON.read_text(encoding="utf-8")) if PRUNED_TOOLS_JSON.exists() else []
    slug_set = sorted(set(s.strip().strip("/") for s in slugs if s and s.strip()) | {
        "enterprise-agent-snn-neuromorphic-simulator",
    })
    sig_set = sorted(set(s.strip().strip("/") for s in sig_slugs if s and s.strip()))
    tool_set = sorted(set(s.strip().strip("/") for s in tool_slugs if s and s.strip()) | {
        "enterprise-agent-snn-neuromorphic-simulator",
    })
    array_body = ",\n".join(f'  {json.dumps(s)}' for s in slug_set)
    replacement = f"const RETIRED_SLUGS = new Set([\n{array_body},\n]);"

    sig_body = ",\n".join(f'  {json.dumps(s)}' for s in sig_set)
    sig_replacement = f"const RETIRED_SIGNAL_SLUGS = new Set([\n{sig_body},\n]);"

    tool_body = ",\n".join(f'  {json.dumps(s)}' for s in tool_set)
    tool_replacement = f"const RETIRED_TOOL_SLUGS = new Set([\n{tool_body},\n]);"

    src = WORKER_JS.read_text(encoding="utf-8")
    updated, n = re.subn(
        r"const RETIRED_SLUGS = new Set\(\[[\s\S]*?\]\);",
        replacement,
        src,
        count=1,
    )
    if n != 1:
        raise RuntimeError("Could not locate RETIRED_SLUGS block in worker-edge-seo.js")
    if "const RETIRED_SIGNAL_SLUGS = new Set(" in updated:
        updated, _ = re.subn(
            r"const RETIRED_SIGNAL_SLUGS = new Set\(\[[\s\S]*?\]\);",
            sig_replacement,
            updated,
            count=1,
        )
    else:
        updated = updated.replace(replacement, replacement + "\n\n" + sig_replacement, 1)

    if "const RETIRED_TOOL_SLUGS = new Set(" in updated:
        updated, _ = re.subn(
            r"const RETIRED_TOOL_SLUGS = new Set\(\[[\s\S]*?\]\);",
            tool_replacement,
            updated,
            count=1,
        )
    else:
        updated = updated.replace(sig_replacement, sig_replacement + "\n\n" + tool_replacement, 1)

    # Ensure /signals/<slug> and /tools/<slug> 410 handlers are present
    if 'path.startsWith("/signals/")' not in updated:
        target = '    // 2. Canonical trailing-slash 301 for extensionless paths'
        sig_handler = '''    if (path.startsWith("/signals/")) {
      const slug = path.slice("/signals/".length).replace(/\\/$/, "");
      if (slug && !slug.includes("/") && RETIRED_SIGNAL_SLUGS.has(slug)) {
        return new Response(HTML_410, {
          status: 410,
          headers: {
            "Content-Type": "text/html; charset=utf-8",
            "X-Robots-Tag": "noindex, follow",
            "Cache-Control": "public, max-age=86400",
          },
        });
      }
    }

'''
        updated = updated.replace(target, sig_handler + target, 1)

    if 'RETIRED_TOOL_SLUGS.has(' not in updated:
        target = '    // 2. Canonical trailing-slash 301 for extensionless paths'
        tool_handler = '''    if (path.startsWith("/tools/")) {
      const slug = path.slice("/tools/".length).replace(/\\/$/, "");
      if (slug && !slug.includes("/") && RETIRED_TOOL_SLUGS.has(slug)) {
        return new Response(HTML_410, {
          status: 410,
          headers: {
            "Content-Type": "text/html; charset=utf-8",
            "X-Robots-Tag": "noindex, follow",
            "Cache-Control": "public, max-age=86400",
          },
        });
      }
    }

'''
        updated = updated.replace(target, tool_handler + target, 1)

    WORKER_JS.write_text(updated, encoding="utf-8")
    print(f"Synced {len(slug_set)} retired solution + {len(sig_set)} signal + {len(tool_set)} tool slugs into {WORKER_JS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
