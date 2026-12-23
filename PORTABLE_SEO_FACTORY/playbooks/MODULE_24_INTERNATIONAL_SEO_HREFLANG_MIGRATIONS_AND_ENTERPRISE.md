# MODULE 24: International SEO, Hreflang, Zero-Drop Migrations & Enterprise Crawl Engineering

> **Who This Is For:** Technical SEO agencies handling multi-country websites, SaaS/ecommerce replatforms, Shopify/WordPress/Next.js migrations, and high-URL enterprise sites (10k–1M+ pages).
> **Companion Tools:** `python3 factory.py hreflang`, `python3 factory.py migrate`, `python3 factory.py decay`, `python3 factory.py log-audit`, `python3 factory.py crawl`.

---

## 1. Multi-Region Architecture Decision Matrix (Growth Scale Vol V)

| Structure | Example | When to Use | SEO Authority Sharing | Cost / Ops |
|---|---|---|---|---|
| **Subfolder** *(Recommended Default)* | `brand.com/en-gb/`, `brand.com/de/` | 90% of B2B SaaS, ecom & SMB expansions | **Strongest** (unified domain authority) | Lowest |
| **ccTLD** | `brand.de`, `brand.co.uk` | Large regional brands with local legal entities & distinct link teams | Split per domain (slow ramp) | Highest |
| **Subdomain** | `de.brand.com` | Separate CMS/hosting infrastructure forced by legacy IT | Partial / weaker | Medium |

### Strict Hreflang Invariants (Validate via `engines/hreflang_and_international_engine.py`)
1. **Valid BCP-47 Codes Only:** Always use `en-GB` (NEVER `en-UK`!) and hyphens (NEVER underscores `en_US`).
2. **Bidirectional Reciprocity:** If Page A declares alternate Page B, Page B **must** declare alternate Page A — missing return tags void the entire cluster!
3. **Self-Referential Entry:** Every page lists itself in its own `hreflang` block.
4. **Canonical Parity:** Never point `hreflang` at a URL that canonicalizes elsewhere or returns `301`/`404`/`noindex`.
5. **Always Include `x-default`:** Point unmatched global visitors to your international selector or primary English fallback.
6. **Never Auto-IP-Redirect Googlebot:** US-based Googlebot will only ever crawl your US locale and miss EU/APAC pages entirely! Show a dismissible locale banner instead.

---

## 2. Zero-Drop Website Migration Playbook (Domain / CMS / URL Changes)

80% of traffic crashes after redesigns come from broken 1:1 redirects or dropped pre-rendered HTML. Run `engines/redirect_migration_validator.py` on **every** migration before launch:
1. **Inventory 100% of Legacy URLs:** Merge GSC Pages + Analytics Landing Pages + Backlink Top Pages + Live Crawl + Sitemap.
2. **1:1 Relevance Mapping (No Mass Homepage Redirects!):** Redirecting > 30% of deleted URLs to `/` causes Google to treat them as **Soft 404s**, losing link equity. Use `410 Gone` for genuinely obsolete zero-backlink junk.
3. **Zero Chains & Zero Loops:** Every legacy URL resolves in **1 single `301`/`308` hop** straight to final `200 OK` canonical URL (`_redirects`, Nginx `map`, Vercel `vercel.json`, Cloudflare Bulk CSV, or `.htaccess`).
4. **Cutover & Post-Launch Monitoring:**
   - Verify `staging` has `noindex` removed on launch day (`engines/live_site_crawler.py --url ...`).
   - Submit both old + new XML sitemaps briefly during Google's processing window.
   - Run `log-audit` daily for 14 days to squash unexpected `404`/`5xx` spikes immediately.

---

## 3. Content Decay & Keyword Cannibalization Recovery

Run `python3 factory.py decay --prev-csv ... --curr-csv ... --query-page-csv ...` quarterly:
- **Decayed Winner (`-20%+ clicks` or `+2.5` position drop):** Refresh opening Answer Capsule, update stale benchmarks/year, close competitor sub-query gaps, add fresh internal links from high-authority hubs.
- **Severe Cannibalization (Leader `< 65%` impression share across 2+ URLs):** Pick the URL with stronger backlinks/conversions as survivor, fold unique points from challengers into it, `301` redirect challengers, and update internal anchor links.
- **Soft Cannibalization (`65%–85%` share):** Differentiate Title, H1, and buyer intent sharply (e.g., `/solutions/` = commercial vs `/guides/` = educational).

---

## 4. Two-Wave JavaScript Rendering & Security Headers

- Critical metadata (`<title>`, `<meta description>`, `<link rel="canonical">`, `<h1>`, Answer Capsule, internal `<a href>`, JSON-LD) **must exist in raw SSR/SSG HTML** — never wait for client-side hydration (Wave 2)!
- Ship baseline HTTP security headers (`engines/ci_cd_templates.py` `_headers`): `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy`, and `/.well-known/security.txt`.
