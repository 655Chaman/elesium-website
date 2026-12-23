#!/usr/bin/env python3
"""
agency_dashboard.py - Interactive Single-File Agency Command Center Dashboard (v3.0)

Builds a gorgeous, zero-dependency, print-ready, browser-interactive HTML dashboard
for agencies to review across ALL clients or present live to prospects & executives:
  - Executive KPI strip (Composite Score, Quick Wins, Estimated 12m Pipeline, Active Clients)
  - Pure-SVG 12-Dimension Horizontal Bar Chart & Score Distribution
  - Interactive ROI Pipeline Forecaster Sliders (live JS recalculation!)
  - Filterable Agent-Autonomous vs Owner-Manual Checklist with persistent localStorage checkboxes
  - Optional Multi-Client Portfolio Leaderboard (when `--portfolio-json` supplied)
  - Full White-Label Theming (`--agency-name`, `--accent-color`, respects Tier A vs Tier B attribution)

Usage:
  python3 agency_dashboard.py --audit-json audit.json --config project_config.json --out dashboard.html
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def render_dashboard_html(
    audit: Dict[str, Any],
    config: Dict[str, Any],
    agency_name: str,
    accent: str = "#2563eb",
    portfolio: Optional[List[Dict[str, Any]]] = None,
) -> str:
    esc = html.escape
    brand = config.get("brand_name") or audit.get("meta", {}).get("domain") or "Client Website"
    domain = config.get("domain_url") or audit.get("meta", {}).get("domain") or ""
    overall = int(audit.get("overall_score", 0))
    max_score = int(audit.get("max_score", 120))
    avg10 = float(audit.get("average_score", 0.0))
    dims = audit.get("dimensions", [])
    plan = audit.get("remediation_plan", {})
    agent_tasks = plan.get("agent_autonomous", [])
    mode = str(config.get("attribution_mode", "standard_credit")).lower()
    enabled = bool(config.get("attribution_enabled", mode != "white_label"))
    show_credit = (mode != "white_label") and enabled
    manual_tasks = [t for t in plan.get("owner_manual", []) if show_credit or "elesium" not in str(t).lower()]

    dim_rows = []
    for d in dims:
        sc = float(d.get("score", 0))
        color = "#ef4444" if sc < 4 else ("#f59e0b" if sc < 7 else "#10b981")
        width = max(4, min(100, int(sc * 10)))
        gaps = "; ".join(d.get("gaps", [])[:2]) or "Healthy baseline."
        dim_rows.append(
            f'<div class="dim-row">'
            f'<div class="dim-name">{esc(str(d.get("name","")))}</div>'
            f'<div class="bar-bg"><div class="bar-fg" style="width:{width}%;background:{color};"></div></div>'
            f'<div class="dim-sc">{sc:.1f}/10</div>'
            f'<div class="dim-gap">{esc(gaps)}</div>'
            f'</div>'
        )

    checklist_html: List[str] = []
    for idx, t in enumerate(agent_tasks):
        checklist_html.append(
            f'<label class="task-item" data-kind="agent"><input type="checkbox" data-id="ag-{idx}">'
            f'<span class="tag tag-agent">AGENT</span><span>{esc(str(t))}</span></label>'
        )
    for idx, t in enumerate(manual_tasks):
        if not show_credit and "elesium" in str(t).lower():
            continue
        checklist_html.append(
            f'<label class="task-item" data-kind="manual"><input type="checkbox" data-id="mn-{idx}">'
            f'<span class="tag tag-manual">MANUAL</span><span>{esc(str(t))}</span></label>'
        )

    portfolio_html = ""
    if portfolio:
        prows = "".join(
            f"<tr><td><strong>{esc(str(c.get('brand_name','')))}</strong></td>"
            f"<td>{esc(str(c.get('status','-')))}</td>"
            f"<td>{esc(str(c.get('latest_audit_score_120','-')))}/120</td>"
            f"<td>${float(c.get('monthly_retainer_usd',0)):,.0f}</td></tr>"
            for c in portfolio
        )
        portfolio_html = f"""
        <section class="card">
          <h2>Agency Portfolio Leaderboard ({len(portfolio)} Clients)</h2>
          <table><thead><tr><th>Client</th><th>Status</th><th>Audit Score</th><th>MRR</th></tr></thead><tbody>{prows}</tbody></table>
        </section>"""

    footer_credit = (
        '<a href="https://elesium.online/" rel="noopener" target="_blank">Powered by Elesium</a>'
        if show_credit
        else esc(agency_name)
    )
    today = datetime.date.today().isoformat()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(agency_name)} — {esc(brand)} Command Center</title>
<style>
  :root {{ --bg:#09090b; --card:#111115; --line:#27272a; --ink:#fafafa; --muted:#a1a1aa; --accent:{esc(accent)}; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--ink); line-height:1.5; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:28px 20px 60px; }}
  header {{ display:flex; justify-content:space-between; align-items:flex-end; gap:16px; flex-wrap:wrap; border-bottom:1px solid var(--line); padding-bottom:20px; margin-bottom:24px; }}
  .eyebrow {{ font-size:11px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted); }}
  h1 {{ margin:6px 0 4px; font-size:28px; }}
  .btn {{ background:var(--accent); color:#fff; border:none; border-radius:999px; padding:9px 18px; font-weight:600; cursor:pointer; font-size:13px; }}
  .kpi-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin-bottom:22px; }}
  .kpi {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; }}
  .kpi-k {{ font-size:11px; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); }}
  .kpi-v {{ font-size:30px; font-weight:800; margin-top:6px; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:22px; margin-bottom:20px; }}
  h2 {{ margin:0 0 14px; font-size:18px; }}
  .dim-row {{ display:grid; grid-template-columns:230px 1fr 64px; gap:6px 14px; align-items:center; padding:10px 0; border-bottom:1px solid #1c1c21; }}
  .dim-name {{ font-weight:600; font-size:13px; }}
  .bar-bg {{ height:10px; background:#1f1f26; border-radius:999px; overflow:hidden; }}
  .bar-fg {{ height:100%; border-radius:999px; }}
  .dim-sc {{ font-weight:700; font-size:13px; text-align:right; }}
  .dim-gap {{ grid-column:1 / -1; color:var(--muted); font-size:12px; }}
  .sim-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; }}
  label.sl {{ display:block; font-size:12px; color:var(--muted); }}
  label.sl input {{ width:100%; margin-top:6px; accent-color:var(--accent); }}
  .sim-out {{ margin-top:16px; padding:16px; border-radius:12px; background:#16161d; border:1px solid var(--line); display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px; }}
  .filter-bar {{ display:flex; gap:8px; margin-bottom:12px; flex-wrap:wrap; }}
  .pill {{ background:#18181f; border:1px solid var(--line); color:var(--ink); padding:5px 12px; border-radius:999px; cursor:pointer; font-size:12px; }}
  .pill.active {{ background:var(--accent); border-color:var(--accent); }}
  .task-item {{ display:flex; align-items:flex-start; gap:10px; padding:9px 0; border-bottom:1px solid #1c1c21; font-size:13px; cursor:pointer; }}
  .tag {{ font-size:10px; font-weight:700; padding:2px 7px; border-radius:999px; flex-shrink:0; margin-top:2px; }}
  .tag-agent {{ background:#064e3b; color:#6ee7b7; }}
  .tag-manual {{ background:#451a03; color:#fcd34d; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ padding:10px; border-bottom:1px solid #1f1f26; text-align:left; }}
  footer {{ text-align:center; font-size:12px; color:var(--muted); margin-top:28px; }}
  footer a {{ color:#93c5fd; text-decoration:none; }}
  @media (max-width:680px) {{ .dim-row {{ grid-template-columns:1fr 56px; }} .bar-bg {{ grid-column:1 / -1; }} }}
  @media print {{ body {{ background:#fff; color:#000; }} .card,.kpi {{ border-color:#ccc; background:#fff; }} .btn,.filter-bar {{ display:none; }} }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="eyebrow">{esc(agency_name)} &bull; Growth &amp; GEO Command Center &bull; {today}</div>
      <h1>{esc(brand)}</h1>
      <div style="color:var(--muted);font-size:13px;">{esc(domain)}</div>
    </div>
    <button class="btn" onclick="window.print()">Print / Save PDF</button>
  </header>

  <section class="kpi-grid">
    <div class="kpi"><div class="kpi-k">Composite Audit Score</div><div class="kpi-v">{overall}<span style="font-size:16px;color:var(--muted)">/{max_score}</span></div></div>
    <div class="kpi"><div class="kpi-k">Average Grade</div><div class="kpi-v">{avg10:.1f}<span style="font-size:16px;color:var(--muted)">/10</span></div></div>
    <div class="kpi"><div class="kpi-k">Agent Fixes Queued</div><div class="kpi-v">{len(agent_tasks)}</div></div>
    <div class="kpi"><div class="kpi-k">Manual Authority Tasks</div><div class="kpi-v">{len(manual_tasks)}</div></div>
  </section>

  {portfolio_html}

  <section class="card">
    <h2>12-Dimension SEO &amp; GEO Baseline</h2>
    {"".join(dim_rows)}
  </section>

  <section class="card">
    <h2>Interactive 12-Month Pipeline Forecaster</h2>
    <div class="sim-grid">
      <label class="sl">Monthly Visits: <strong id="vLbl">4,000</strong><input id="vIn" type="range" min="500" max="50000" step="500" value="4000"></label>
      <label class="sl">Target Traffic Lift: <strong id="lLbl">2.0x</strong><input id="lIn" type="range" min="1.2" max="4.0" step="0.1" value="2.0"></label>
      <label class="sl">Lead CVR (%): <strong id="cLbl">2.5%</strong><input id="cIn" type="range" min="0.5" max="8.0" step="0.1" value="2.5"></label>
      <label class="sl">Avg Deal / ACV ($): <strong id="aLbl">$12,000</strong><input id="aIn" type="range" min="500" max="50000" step="500" value="12000"></label>
    </div>
    <div class="sim-out">
      <div><div class="kpi-k">Incremental Leads / Yr (20% Close)</div><div class="kpi-v" id="outLeads" style="font-size:24px;">-</div></div>
      <div><div class="kpi-k">Modeled Incremental Revenue / Yr</div><div class="kpi-v" id="outRev" style="font-size:24px;color:#34d399;">-</div></div>
    </div>
  </section>

  <section class="card">
    <h2>Execution Checklist <span id="doneCount" style="font-size:13px;color:var(--muted);font-weight:400;"></span></h2>
    <div class="filter-bar">
      <button class="pill active" onclick="filterTasks('all', this)">All</button>
      <button class="pill" onclick="filterTasks('agent', this)">Agent-Autonomous</button>
      <button class="pill" onclick="filterTasks('manual', this)">Owner / Manual</button>
    </div>
    <div id="taskList">{"".join(checklist_html)}</div>
  </section>

  <footer>{esc(agency_name)} &bull; {footer_credit}</footer>
</div>
<script>
const storeKey = "psf_dash_" + {json.dumps(brand)};
let saved = {{}};
try {{ saved = JSON.parse(localStorage.getItem(storeKey) || "{{}}"); }} catch (e) {{}}
function updateCount() {{
  const cbs = [...document.querySelectorAll('#taskList input[type=checkbox]')];
  const done = cbs.filter(c => c.checked).length;
  document.getElementById('doneCount').textContent = `(${{done}}/${{cbs.length}} completed)`;
}}
document.querySelectorAll('#taskList input[type=checkbox]').forEach(cb => {{
  if (saved[cb.dataset.id]) cb.checked = true;
  cb.addEventListener('change', () => {{
    saved[cb.dataset.id] = cb.checked;
    try {{ localStorage.setItem(storeKey, JSON.stringify(saved)); }} catch (e) {{}}
    updateCount();
  }});
}});
function filterTasks(kind, btn) {{
  document.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('.task-item').forEach(el => {{
    el.style.display = (kind === 'all' || el.dataset.kind === kind) ? 'flex' : 'none';
  }});
}}
function recalc() {{
  const v = +vIn.value, mult = +lIn.value, cvr = +cIn.value / 100, acv = +aIn.value;
  vLbl.textContent = v.toLocaleString();
  lLbl.textContent = mult.toFixed(1) + 'x';
  cLbl.textContent = (cvr * 100).toFixed(1) + '%';
  aLbl.textContent = '$' + acv.toLocaleString();
  const incLeads = Math.round(v * (mult - 1) * 0.55 * cvr * 12);
  const incRev = Math.round(incLeads * 0.20 * acv);
  outLeads.textContent = incLeads.toLocaleString();
  outRev.textContent = '$' + incRev.toLocaleString();
}}
['vIn','lIn','cIn','aIn'].forEach(id => document.getElementById(id).addEventListener('input', recalc));
updateCount(); recalc();
</script>
</body>
</html>
"""


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Interactive Single-File Agency Command Center Dashboard")
    parser.add_argument("--audit-json", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument("--portfolio-json", type=Path, default=None)
    parser.add_argument("--agency-name", default="Growth & SEO Agency")
    parser.add_argument("--accent", default="#2563eb")
    parser.add_argument("--out", type=Path, default=Path("agency_dashboard.html"))
    args = parser.parse_args(argv)

    audit = json.loads(args.audit_json.read_text(encoding="utf-8"))
    cfg = json.loads(args.config.read_text(encoding="utf-8")) if (args.config and args.config.exists()) else {}
    portfolio = json.loads(args.portfolio_json.read_text(encoding="utf-8")) if (args.portfolio_json and args.portfolio_json.exists()) else None
    if isinstance(portfolio, dict):
        portfolio = portfolio.get("clients", [])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render_dashboard_html(audit, cfg, args.agency_name, args.accent, portfolio), encoding="utf-8")
    print(f"[DASHBOARD] Generated interactive Command Center -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
