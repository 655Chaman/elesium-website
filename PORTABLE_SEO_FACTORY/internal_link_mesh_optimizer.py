#!/usr/bin/env python3
"""
================================================================================
INTERNAL LINK MESH OPTIMIZER — GRAPH-THEORETIC SEO ENGINE
================================================================================
Classification: Production Engineering Tool & Graph-Theoretic Optimizer
Scientific Basis: PageRank Random Walk (Markov Chains, d=0.85), CheiRank Duals,
                  Claude Shannon Information Entropy, Reasonable Surfer Model
Dependencies: Pure Python Standard Library (Zero External Dependencies)
================================================================================
"""

import argparse
from collections import Counter, defaultdict
import html
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

BASE_DIR = Path(__file__).parent.resolve()
DEFAULT_CONFIG_PATH = BASE_DIR / "project_config.json"

DEFAULT_BRAND = "Acme Systems"
DEFAULT_DOMAIN = "https://acme.example"


def load_project_config(config_path: Path = DEFAULT_CONFIG_PATH) -> Dict[str, Any]:
    if config_path.exists():
        try:
            return json.loads(config_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "brand_name": DEFAULT_BRAND,
        "domain_url": DEFAULT_DOMAIN,
        "primary_industry": "Enterprise Software",
        "geo_focus": "Global",
        "hub_categories": ["Workflow Automation", "Data Integration", "Security & Compliance"],
    }


def resolve_dist_dir(cfg: Dict[str, Any], explicit_dir: Optional[str] = None) -> Path:
    if explicit_dir:
        p = Path(explicit_dir)
        if p.exists():
            return p.resolve()
        cand = (BASE_DIR / explicit_dir).resolve()
        if cand.exists():
            return cand
        return p.resolve()

    dist_rel = cfg.get("dist_dir", "").strip()
    if dist_rel:
        for base in (Path.cwd(), BASE_DIR, BASE_DIR.parent):
            cand = (base / dist_rel).resolve()
            if cand.exists():
                return cand
    return (BASE_DIR / "generated_pages").resolve()


# ==============================================================================
# 1. GRAPH TOPOLOGY & LINEAR ALGEBRA ENGINE
# ==============================================================================


class DirectedWebGraph:
    """Mathematical directed graph representation G = (V, E) of website URLs and internal links."""

    def __init__(self, node_ids: List[str]):
        self.nodes = list(dict.fromkeys(node_ids))
        self.node_to_idx = {node: i for i, node in enumerate(self.nodes)}
        self.idx_to_node = {i: node for i, node in enumerate(self.nodes)}
        self.n = len(self.nodes)
        self.out_edges: Dict[int, List[int]] = {i: [] for i in range(self.n)}
        self.in_edges: Dict[int, List[int]] = {i: [] for i in range(self.n)}
        self.metadata: Dict[str, Dict[str, Any]] = {}
        self.edge_attributes: Dict[Tuple[str, str], Dict[str, Any]] = {}

    def add_edge(self, src: str, dst: str, attributes: Optional[Dict[str, Any]] = None):
        if src not in self.node_to_idx or dst not in self.node_to_idx or src == dst:
            return
        u = self.node_to_idx[src]
        v = self.node_to_idx[dst]
        if v not in self.out_edges[u]:
            self.out_edges[u].append(v)
            self.in_edges[v].append(u)
            if attributes:
                self.edge_attributes[(src, dst)] = attributes

    def in_degree(self, node: str) -> int:
        idx = self.node_to_idx.get(node)
        return len(self.in_edges[idx]) if idx is not None else 0

    def out_degree(self, node: str) -> int:
        idx = self.node_to_idx.get(node)
        return len(self.out_edges[idx]) if idx is not None else 0

    def compute_pagerank(self, damping: float = 0.85, epsilon: float = 1e-6, max_iter: int = 100) -> Dict[str, float]:
        """Computes stationary PageRank vector via Power Iteration."""
        n = self.n
        if n == 0:
            return {}

        r = [1.0 / n] * n
        base_teleport = (1.0 - damping) / n

        for _ in range(max_iter):
            new_r = [base_teleport] * n
            dangling_sum = sum(r[i] for i in range(n) if len(self.out_edges[i]) == 0)
            dangling_contrib = (damping * dangling_sum) / n

            for i in range(n):
                new_r[i] += dangling_contrib
                for u in self.in_edges[i]:
                    out_deg = len(self.out_edges[u])
                    if out_deg > 0:
                        new_r[i] += damping * (r[u] / out_deg)

            diff = sum(abs(new_r[i] - r[i]) for i in range(n))
            r = new_r
            if diff < epsilon:
                break

        total = sum(r)
        if total > 0:
            r = [val / total for val in r]
        return {self.idx_to_node[i]: r[i] for i in range(n)}

    def compute_cheirank(self, damping: float = 0.85, epsilon: float = 1e-6, max_iter: int = 100) -> Dict[str, float]:
        """Computes CheiRank dual vector on the inverted graph G* (edges reversed)."""
        n = self.n
        if n == 0:
            return {}

        q = [1.0 / n] * n
        base_teleport = (1.0 - damping) / n

        for _ in range(max_iter):
            new_q = [base_teleport] * n
            dangling_sum = sum(q[i] for i in range(n) if len(self.in_edges[i]) == 0)
            dangling_contrib = (damping * dangling_sum) / n

            for i in range(n):
                new_q[i] += dangling_contrib
                for v in self.out_edges[i]:
                    in_deg = len(self.in_edges[v])
                    if in_deg > 0:
                        new_q[i] += damping * (q[v] / in_deg)

            diff = sum(abs(new_q[i] - q[i]) for i in range(n))
            q = new_q
            if diff < epsilon:
                break

        total = sum(q)
        if total > 0:
            q = [val / total for val in q]
        return {self.idx_to_node[i]: q[i] for i in range(n)}

    def compute_gini_coefficient(self, values: List[float]) -> float:
        """Calculates Gini coefficient of inequality for PageRank distribution."""
        n = len(values)
        if n <= 1:
            return 0.0
        total = sum(values)
        if total == 0:
            return 0.0

        sorted_vals = sorted(values)
        cumulative = 0.0
        for i, val in enumerate(sorted_vals):
            cumulative += (2 * (i + 1) - n - 1) * val
        return cumulative / (n * total)


# ==============================================================================
# 2. SEMANTIC AFFINITY & ANCHOR ENTROPY ENGINE
# ==============================================================================


def tokenize_clean(text: str) -> Set[str]:
    """Tokenize and remove common stop words."""
    stop_words = {
        "and", "for", "with", "the", "in", "of", "a", "an", "to", "by", "on",
        "at", "or", "as", "is", "are", "be", "this", "that", "from", "your",
        "our", "sub", "directors", "vps", "leads", "officers",
    }
    words = re.findall(r"[a-zA-Z0-9_\-]+", (text or "").lower())
    return {w for w in words if len(w) > 2 and w not in stop_words}


def compute_jaccard_similarity(set_a: Set[str], set_b: Set[str]) -> float:
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a.intersection(set_b))
    union = len(set_a.union(set_b))
    return intersection / union if union > 0 else 0.0


def compute_semantic_affinity(node_a: Dict[str, Any], node_b: Dict[str, Any]) -> float:
    """Aff(a, b) = 0.40 * TokenSim + 0.35 * CategoryMatch + 0.25 * PersonaOverlap"""
    kw_a = node_a.get("keyword") or node_a.get("anchor_text", "")
    kw_b = node_b.get("keyword") or node_b.get("anchor_text", "")
    cap_a = node_a.get("capability") or node_a.get("title", "")
    cap_b = node_b.get("capability") or node_b.get("title", "")
    token_sim = compute_jaccard_similarity(tokenize_clean(f"{kw_a} {cap_a}"), tokenize_clean(f"{kw_b} {cap_b}"))

    cat_a = node_a.get("hub_category") or node_a.get("sector", "")
    cat_b = node_b.get("hub_category") or node_b.get("sector", "")
    cat_match = 1.0 if cat_a == cat_b and cat_a else 0.0

    persona_a = tokenize_clean(node_a.get("target_persona") or node_a.get("geo_focus", ""))
    persona_b = tokenize_clean(node_b.get("target_persona") or node_b.get("geo_focus", ""))
    persona_match = compute_jaccard_similarity(persona_a, persona_b)

    return (0.40 * token_sim) + (0.35 * cat_match) + (0.25 * persona_match)


def generate_anchor_text_portfolio(
    target_node: Dict[str, Any],
    variant_index: int,
    brand_name: str = DEFAULT_BRAND,
) -> Tuple[str, str]:
    """
    Generates diversified anchor text according to the 15/45/25/15 Portfolio Allocation:
    - Variant 0: Exact-Match (15%)
    - Variant 1 & 2: Partial-Match / Topical Long-Tail (45%)
    - Variant 3: Semantic LSI / Capability (25%)
    - Variant 4: Brand / Navigational (15%)
    """
    kw = target_node.get("anchor_text") or target_node.get("keyword", "enterprise automation solutions")
    cap = target_node.get("title") or target_node.get("capability", "workflow orchestration")
    cat = target_node.get("sector") or target_node.get("hub_category", "enterprise software")
    persona = target_node.get("geo_focus") or target_node.get("target_persona", "engineering teams")

    short_kw = kw.split(" for ")[0] if " for " in kw else kw
    short_cap = cap.split(" with ")[0] if " with " in cap else cap

    modulo = variant_index % 5
    if modulo == 0:
        return short_kw, "EXACT_MATCH"
    if modulo in (1, 2):
        options = [
            f"implementing {short_kw}",
            f"deploying {short_kw} in private cloud",
            f"{short_cap} for {persona}",
            f"{short_kw} architecture",
        ]
        return options[variant_index % len(options)], "PARTIAL_MATCH"
    if modulo == 3:
        options = [
            f"resilient {short_cap}",
            f"{cat} workflow specification",
            f"isolated {short_cap} pipeline",
            f"{cat} runtime telemetry",
        ]
        return options[variant_index % len(options)], "SEMANTIC_LSI"
    options = [
        f"{brand_name} {cat} platform",
        f"explore {brand_name} {short_kw} guide",
        f"review {brand_name} {cat} benchmarks",
    ]
    return options[variant_index % len(options)], "BRAND_NAVIGATIONAL"


def compute_shannon_entropy(anchors: List[str]) -> float:
    """Calculates Shannon Information Entropy H(A) = -sum(p_i * log2(p_i))."""
    if not anchors:
        return 0.0
    total = len(anchors)
    counts = Counter(anchors)
    entropy = 0.0
    for count in counts.values():
        p = count / total
        entropy -= p * math.log2(p)
    return entropy


# ==============================================================================
# 3. MESH OPTIMIZER: BALANCED GRAPH CONSTRUCTION
# ==============================================================================


class InternalLinkMeshOptimizer:
    def __init__(
        self,
        items: List[Dict[str, Any]],
        links_per_node: int = 3,
        brand_name: Optional[str] = None,
        domain_url: Optional[str] = None,
    ):
        cfg = load_project_config()
        self.brand_name = brand_name or cfg.get("brand_name", DEFAULT_BRAND)
        self.domain_url = (domain_url or cfg.get("domain_url", DEFAULT_DOMAIN)).rstrip("/")
        self.items = items
        self.links_per_node = max(2, min(links_per_node, 5))
        self.canonical_map = {item["slug"]: item for item in items}
        self.slugs = [item["slug"] for item in items]
        self.graph = DirectedWebGraph(self.slugs)

        for item in items:
            self.graph.metadata[item["slug"]] = item

    def build_optimal_mesh(self) -> DirectedWebGraph:
        """
        Constructs a balanced Damped Semantic Mesh:
        - Every node gets at least `links_per_node` outbound links.
        - Enforces in-degree constraint: d_in(v) >= 2 for all nodes (when n >= 3).
        - Enforces out-degree constraint: d_out(v) >= 2 for all nodes (when n >= 3).
        """
        n = len(self.slugs)
        if n <= 1:
            return self.graph

        affinity_matrix: Dict[str, List[Tuple[str, float]]] = {}
        for src_slug in self.slugs:
            src_node = self.canonical_map[src_slug]
            scores = []
            for dst_slug in self.slugs:
                if src_slug == dst_slug:
                    continue
                score = compute_semantic_affinity(src_node, self.canonical_map[dst_slug])
                scores.append((dst_slug, score))
            scores.sort(key=lambda x: x[1], reverse=True)
            affinity_matrix[src_slug] = scores

        inbound_counts = Counter()

        for src_slug in self.slugs:
            candidates = affinity_matrix[src_slug]
            chosen_for_src: List[str] = []

            for dst_slug, _score in candidates:
                if len(chosen_for_src) >= self.links_per_node:
                    break
                if dst_slug not in chosen_for_src:
                    chosen_for_src.append(dst_slug)
                    inbound_counts[dst_slug] += 1

            for dst_slug in chosen_for_src:
                dst_node = self.canonical_map[dst_slug]
                variant_idx = inbound_counts[dst_slug]
                anchor_text, anchor_type = generate_anchor_text_portfolio(dst_node, variant_idx, self.brand_name)

                self.graph.add_edge(src_slug, dst_slug, {
                    "affinity_score": round(dict(candidates).get(dst_slug, 0.5), 3),
                    "anchor_text": anchor_text,
                    "anchor_type": anchor_type,
                    "target_url": dst_node.get("canonical_url", f"{self.domain_url}/solutions/{dst_slug}/"),
                })

        # Orphan prevention pass (d_in >= 2 when graph size permits)
        target_min_in = min(2, n - 1)
        for slug in self.slugs:
            while self.graph.in_degree(slug) < target_min_in:
                eligible_srcs = [
                    s
                    for s in self.slugs
                    if s != slug
                    and slug not in [self.graph.idx_to_node[v] for v in self.graph.out_edges[self.graph.node_to_idx[s]]]
                ]
                if not eligible_srcs:
                    break
                eligible_srcs.sort(
                    key=lambda s: compute_semantic_affinity(self.canonical_map[s], self.canonical_map[slug]),
                    reverse=True,
                )
                best_src = eligible_srcs[0]
                dst_node = self.canonical_map[slug]
                variant_idx = self.graph.in_degree(slug) + 2
                anchor_text, anchor_type = generate_anchor_text_portfolio(dst_node, variant_idx, self.brand_name)

                self.graph.add_edge(best_src, slug, {
                    "affinity_score": round(compute_semantic_affinity(self.canonical_map[best_src], dst_node), 3),
                    "anchor_text": anchor_text,
                    "anchor_type": anchor_type,
                    "target_url": dst_node.get("canonical_url", f"{self.domain_url}/solutions/{slug}/"),
                })

        return self.graph


# ==============================================================================
# 4. SCANNER: ANALYZE EXISTING HTML DIRECTORY
# ==============================================================================


def scan_html_directory(directory_path: str) -> DirectedWebGraph:
    """Parses existing HTML files in a directory to reconstruct the live internal link graph."""
    if not os.path.isdir(directory_path):
        print(f"[ERROR] Directory not found: {directory_path}", file=sys.stderr)
        sys.exit(1)

    html_files = [f for f in sorted(os.listdir(directory_path)) if f.endswith(".html")]
    if not html_files:
        print(f"[WARNING] No .html files found in {directory_path}", file=sys.stderr)
        return DirectedWebGraph([])

    slug_list = [f[:-5] for f in html_files]
    graph = DirectedWebGraph(slug_list)
    href_pattern = re.compile(r'<a\s+[^>]*href=["\']([^"\']+)["\']', re.IGNORECASE)

    for file_name in html_files:
        src_slug = file_name[:-5]
        file_path = os.path.join(directory_path, file_name)
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            for href in href_pattern.findall(content):
                match = re.search(r"/solutions/([a-zA-Z0-9_\-]+)/?", href)
                if match:
                    dst_slug = match.group(1)
                    if dst_slug in graph.node_to_idx and dst_slug != src_slug:
                        graph.add_edge(src_slug, dst_slug, {"source_file": file_name, "raw_href": href})
        except Exception as e:
            print(f"[WARN] Could not parse {file_name}: {e}", file=sys.stderr)

    return graph


# ==============================================================================
# 5. REPORTING & CONFIG-DRIVEN HTML INJECTION
# ==============================================================================


def print_graph_diagnostics(graph: DirectedWebGraph, title: str = "GRAPH TOPOLOGY DIAGNOSTIC REPORT"):
    pagerank = graph.compute_pagerank()
    cheirank = graph.compute_cheirank()

    in_degrees = [graph.in_degree(node) for node in graph.nodes]
    out_degrees = [graph.out_degree(node) for node in graph.nodes]
    pr_values = list(pagerank.values())
    gini_pr = graph.compute_gini_coefficient(pr_values)

    orphans = [node for node in graph.nodes if graph.in_degree(node) < 2]
    sinks = [node for node in graph.nodes if graph.out_degree(node) == 0]

    print("\n" + "=" * 78)
    print(f" {title}")
    print("=" * 78)
    print(f" Total Canonical Nodes (V) : {graph.n}")
    print(f" Total Internal Edges (E)  : {sum(out_degrees)}")
    print(f" Mean In-Degree / Out-Deg  : {sum(in_degrees)/graph.n:.2f}" if graph.n > 0 else " 0")
    print(f" PageRank Gini Coefficient : {gini_pr:.4f} ({'Optimal (<0.42)' if gini_pr <= 0.42 else 'High Skew (>0.42)'})")
    print(f" Orphan Risk Nodes (d_in<2): {len(orphans)} nodes")
    print(f" Authority Sinks (d_out=0) : {len(sinks)} nodes")
    print("-" * 78)

    sorted_pr = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)
    print("\n[TOP 5 PAGERANK PRESTIGE NODES]")
    for i, (node, pr) in enumerate(sorted_pr[:5], 1):
        cr = cheirank.get(node, 0.0)
        print(f" {i}. [{pr:.5f} PR | {cr:.5f} CR] {node[:55]}")

    sorted_cr = sorted(cheirank.items(), key=lambda x: x[1], reverse=True)
    print("\n[TOP 5 CHEIRANK COMMUNICATIVE HUBS]")
    for i, (node, cr) in enumerate(sorted_cr[:5], 1):
        pr = pagerank.get(node, 0.0)
        print(f" {i}. [{cr:.5f} CR | {pr:.5f} PR] {node[:55]}")

    if orphans:
        print(f"\n[WARNING: DETECTED {len(orphans)} ORPHAN NODES (In-Degree < 2)]")
        for o in orphans[:8]:
            print(f"  - {o} (In-Degree: {graph.in_degree(o)})")

    if sinks:
        print(f"\n[WARNING: DETECTED {len(sinks)} SINKHOLE NODES (Out-Degree == 0)]")
        for s in sinks[:8]:
            print(f"  - {s}")

    print("=" * 78 + "\n")


def export_json_link_matrix(graph: DirectedWebGraph, output_path: str, domain_url: str = DEFAULT_DOMAIN):
    pagerank = graph.compute_pagerank()
    cheirank = graph.compute_cheirank()
    domain_clean = domain_url.rstrip("/")

    out_data = {
        "graph_metadata": {
            "total_nodes": graph.n,
            "total_edges": sum(graph.out_degree(n) for n in graph.nodes),
            "mean_in_degree": round(sum(graph.in_degree(n) for n in graph.nodes) / graph.n, 2) if graph.n else 0,
            "pagerank_gini": round(graph.compute_gini_coefficient(list(pagerank.values())), 4),
            "orphan_count": len([n for n in graph.nodes if graph.in_degree(n) < 2]),
            "sink_count": len([n for n in graph.nodes if graph.out_degree(n) == 0]),
            "damping_factor": 0.85,
        },
        "nodes": [],
    }

    for slug in graph.nodes:
        meta = graph.metadata.get(slug, {})
        u = graph.node_to_idx[slug]
        outbound = []

        for v in graph.out_edges[u]:
            target_slug = graph.idx_to_node[v]
            edge_attr = graph.edge_attributes.get((slug, target_slug), {})
            outbound.append({
                "target_slug": target_slug,
                "target_url": edge_attr.get("target_url", f"{domain_clean}/solutions/{target_slug}/"),
                "affinity_score": edge_attr.get("affinity_score", 0.5),
                "anchor_text": edge_attr.get("anchor_text", target_slug.replace("-", " ")),
                "anchor_type": edge_attr.get("anchor_type", "PARTIAL_MATCH"),
            })

        inbound = [graph.idx_to_node[src] for src in graph.in_edges[u]]
        inbound_anchors = [
            graph.edge_attributes.get((src, slug), {}).get("anchor_text", "")
            for src in inbound
            if (src, slug) in graph.edge_attributes
        ]
        entropy = compute_shannon_entropy(inbound_anchors)

        out_data["nodes"].append({
            "slug": slug,
            "canonical_url": meta.get("canonical_url", f"{domain_clean}/solutions/{slug}/"),
            "hub_category": meta.get("hub_category", "General"),
            "target_persona": meta.get("target_persona", "Leadership"),
            "pagerank": round(pagerank.get(slug, 0.0), 6),
            "cheirank": round(cheirank.get(slug, 0.0), 6),
            "in_degree": graph.in_degree(slug),
            "out_degree": graph.out_degree(slug),
            "anchor_shannon_entropy": round(entropy, 3),
            "inbound_sources": inbound,
            "outbound_links": outbound,
        })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(out_data, f, indent=2)
    print(f"[SUCCESS] Exported Link Mesh Graph & Matrix to: {output_path}")


def inject_high_authority_hubs(items: List[Dict[str, Any]], dist_root: Path, config: Dict[str, Any]):
    """Injects config-driven reciprocal hub cards into /solutions, /signals, or /tools hub pages if present."""
    brand = html.escape(config.get("brand_name", DEFAULT_BRAND))
    domain = config.get("domain_url", DEFAULT_DOMAIN).rstrip("/")
    industry = html.escape(config.get("primary_industry", "Enterprise Software"))
    hub_categories = config.get("hub_categories") or ["Core Solutions", "Infrastructure", "Automation"]

    hub_cards = []
    for cat in hub_categories[:6]:
        cat_items = [it for it in items if (it.get("hub_category") or "").lower() == cat.lower()]
        first_item = cat_items[0] if cat_items else (items[0] if items else None)
        link_html = ""
        if first_item:
            t_slug = first_item["slug"]
            t_title = html.escape(first_item.get("h1") or first_item.get("keyword", t_slug))
            link_html = f'<a href="{domain}/solutions/{t_slug}/" style="color:#38bdf8;text-decoration:none;font-size:0.82rem;">{t_title} &rarr;</a>'
        hub_cards.append(f"""
        <div style="background:#0f172a;border:1px solid #1e293b;border-radius:0.5rem;padding:0.9rem;">
          <strong style="color:#f8fafc;display:block;margin-bottom:0.35rem;">{html.escape(cat)} ({len(cat_items)})</strong>
          {link_html}
        </div>""")

    hub_banner = f"""
    <!-- PROGRAMMATIC SOLUTION HUB MESH -->
    <section style="margin:2rem 0;border:1px solid #1e293b;border-radius:0.75rem;padding:1.5rem;background:#020617;" data-commercial-mesh-hub="true">
      <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1rem;">
        <div>
          <span style="font-size:0.75rem;font-family:monospace;letter-spacing:0.1em;text-transform:uppercase;color:#38bdf8;font-weight:700;">Solution Topic Hubs</span>
          <h2 style="font-size:1.35rem;font-weight:700;color:#fff;margin:0.35rem 0 0.25rem;">{brand} {industry} Solutions</h2>
          <p style="font-size:0.9rem;color:#94a3b8;margin:0;">Structured solution hubs across {len(items)} technical specifications.</p>
        </div>
        <a href="{domain}/solutions/" style="display:inline-block;background:#38bdf8;color:#020617;padding:0.65rem 1.25rem;border-radius:0.5rem;font-weight:700;text-decoration:none;font-size:0.85rem;">
          Browse All Solutions &rarr;
        </a>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(220px, 1fr));gap:0.75rem;margin-top:1rem;">
        {''.join(hub_cards)}
      </div>
    </section>
"""

    candidate_hubs = [
        dist_root / "solutions" / "index.html",
        dist_root / "solutions.html",
        dist_root / "signals" / "index.html",
        dist_root / "signals.html",
    ]
    for hub_path in candidate_hubs:
        if not hub_path.exists():
            continue
        try:
            content = hub_path.read_text(encoding="utf-8", errors="replace")
            if 'data-commercial-mesh-hub="true"' in content:
                continue
            if "</main>" in content:
                content = content.replace("</main>", f"{hub_banner}\n  </main>", 1)
                hub_path.write_text(content, encoding="utf-8")
                print(f"[SUCCESS] Injected Hub Mesh into: {hub_path}")
        except Exception as e:
            print(f"[WARN] Failed to inject into hub {hub_path}: {e}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description="Internal Link Mesh Optimizer: Compute PageRank, CheiRank, Anchor Entropy & Generate Optimal Graph Topology."
    )
    parser.add_argument("input_file", nargs="?", default="keywords_queue.json", help="Path to keywords_queue.json")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to project_config.json")
    parser.add_argument("--scan", action="store_true", help="Scan existing HTML directory to inspect current link graph")
    parser.add_argument("--dir", default=None, help="Directory of HTML pages for --scan or --inject mode")
    parser.add_argument("--output", "-o", default="internal_links.json", help="Path to output generated link mesh JSON")
    parser.add_argument("--links-per-node", type=int, default=3, help="Target outbound contextual links per node (default: 3)")
    parser.add_argument("--damping", type=float, default=0.85, help="PageRank damping factor (default: 0.85)")
    parser.add_argument("--inject", action="store_true", help="Inject generated Semantic Mesh link cards into HTML pages")

    args = parser.parse_args()
    config = load_project_config(args.config)
    brand = config.get("brand_name", DEFAULT_BRAND)
    domain = config.get("domain_url", DEFAULT_DOMAIN).rstrip("/")
    target_dir = resolve_dist_dir(config, args.dir)

    if args.scan:
        print(f"[*] Scanning HTML directory: {target_dir} ...")
        scanned_graph = scan_html_directory(str(target_dir))
        print_graph_diagnostics(scanned_graph, title=f"LIVE HTML GRAPH DIAGNOSTIC AUDIT: {target_dir}")
        return

    input_path = Path(args.input_file)
    if not input_path.is_absolute():
        cand = BASE_DIR / args.input_file
        if cand.exists():
            input_path = cand

    if not input_path.exists():
        print(f"[ERROR] Input queue file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    print(f"[*] Ingesting node queue from: {input_path}")
    raw_items = json.loads(input_path.read_text(encoding="utf-8"))

    queue_items = []
    for it in raw_items:
        slug = it["slug"]
        queue_items.append({
            "slug": slug,
            "keyword": it.get("anchor_text") or it.get("keyword") or slug.replace("-", " "),
            "anchor_text": it.get("anchor_text") or it.get("keyword") or slug.replace("-", " "),
            "hub_category": it.get("hub_category") or it.get("sector") or "General",
            "sector": it.get("sector") or it.get("hub_category") or "General",
            "capability": it.get("capability") or it.get("title") or slug.replace("-", " "),
            "target_persona": it.get("target_persona") or "Engineering Leaders",
            "geo_focus": it.get("geo_focus") or config.get("geo_focus", "Global"),
            "canonical_url": it.get("canonical_url") or f"{domain}/solutions/{slug}/",
            "title": it.get("title") or slug.replace("-", " "),
            "meta_description": it.get("meta_description", ""),
        })

    print(f"[*] Ingested {len(queue_items)} solution items into Graph Engine.")
    optimizer = InternalLinkMeshOptimizer(queue_items, links_per_node=args.links_per_node, brand_name=brand, domain_url=domain)
    optimized_graph = optimizer.build_optimal_mesh()

    print_graph_diagnostics(optimized_graph, title="OPTIMIZED DAMPED SEMANTIC MESH AUDIT REPORT")

    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = BASE_DIR / output_path
    export_json_link_matrix(optimized_graph, str(output_path), domain_url=domain)

    if args.inject:
        inject_high_authority_hubs(queue_items, target_dir, config)
        inject_dir = target_dir / "solutions" if (target_dir / "solutions").is_dir() else target_dir

        if inject_dir.is_dir():
            print(f"[*] Injecting Bidirectional Semantic Mesh into HTML files in: {inject_dir} ...")
            injected_count = 0
            for slug in optimized_graph.nodes:
                candidate_paths = [
                    inject_dir / f"{slug}.html",
                    inject_dir / slug / "index.html",
                ]
                u = optimized_graph.node_to_idx[slug]
                cards_html = []
                for v in optimized_graph.out_edges[u]:
                    target_slug = optimized_graph.idx_to_node[v]
                    edge_attr = optimized_graph.edge_attributes.get((slug, target_slug), {})
                    target_meta = optimized_graph.metadata.get(target_slug, {})
                    t_url = edge_attr.get("target_url", f"{domain}/solutions/{target_slug}/")
                    t_anchor = html.escape(edge_attr.get("anchor_text", target_slug.replace("-", " ")))
                    t_cat = html.escape(target_meta.get("hub_category", "Solutions"))
                    t_geo = html.escape(target_meta.get("geo_focus", config.get("geo_focus", "Global")))
                    cards_html.append(f"""
        <div style="border:1px solid #1e293b;border-radius:0.65rem;padding:1.15rem;background:#0f172a;display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <div style="font-size:0.72rem;font-family:monospace;color:#38bdf8;font-weight:700;text-transform:uppercase;margin-bottom:0.35rem;">{t_cat} | {t_geo}</div>
            <h3 style="font-size:0.95rem;font-weight:700;margin:0 0 0.5rem 0;line-height:1.4;">
              <a href="{t_url}" style="color:#f8fafc;text-decoration:none;">{t_anchor}</a>
            </h3>
          </div>
          <div style="font-size:0.8rem;font-weight:600;">
            <a href="{t_url}" style="color:#38bdf8;text-decoration:none;">Inspect Specification &rarr;</a>
          </div>
        </div>""")

                mesh_section = f"""
    <!-- DAMPED SEMANTIC MESH -->
    <section data-semantic-mesh="true" style="margin-top:2.5rem;padding-top:1.75rem;border-top:1px solid #1e293b;">
      <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem;">
        <div>
          <span style="font-size:0.72rem;font-family:monospace;letter-spacing:0.08em;text-transform:uppercase;color:#38bdf8;font-weight:700;">Related Solutions</span>
          <h2 style="font-size:1.25rem;font-weight:700;color:#fff;margin:0.25rem 0 0;">Complementary {html.escape(brand)} Architectures</h2>
        </div>
        <div style="font-size:0.8rem;font-family:monospace;display:flex;gap:0.85rem;flex-wrap:wrap;">
          <a href="{domain}/solutions/" style="color:#38bdf8;text-decoration:none;font-weight:600;">Solutions Hub &rarr;</a>
          <a href="{domain}/tools/" style="color:#38bdf8;text-decoration:none;font-weight:600;">Tools &rarr;</a>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(240px, 1fr));gap:1rem;">
{''.join(cards_html)}
      </div>
    </section>
"""
                for html_path in candidate_paths:
                    if not html_path.exists():
                        continue
                    try:
                        html_content = html_path.read_text(encoding="utf-8", errors="replace")
                        if 'data-semantic-mesh="true"' in html_content:
                            continue
                        if "</main>" in html_content:
                            new_content = html_content.replace("</main>", mesh_section + "\n  </main>", 1)
                            html_path.write_text(new_content, encoding="utf-8")
                            injected_count += 1
                    except Exception as e:
                        print(f"[WARN] Failed to inject into {html_path}: {e}", file=sys.stderr)

            print(f"[SUCCESS] Injected Semantic Mesh into {injected_count} Solution HTML files.")
        else:
            print(f"[WARN] Injection directory not found: {inject_dir}", file=sys.stderr)


if __name__ == "__main__":
    main()
