# License, Commercial Agency Tiers & Safe Attribution Policy

## 1. Two Commercial Licensing SKUs

### Tier A: Standard Growth Edition (`attribution_enabled: true`)
For founders, in-house marketers, and builders deploying the kit on their own domains at entry pricing:
- Full commercial usage of all scripts, templates, calculators, and playbooks on the licensed domain.
- Requires a **clean, visible, brand-anchor credit** (`attribution_mode: "standard_credit"`).

### Tier B: White-Label Agency Edition (`attribution_enabled: false`)
For agencies and consultants billing client retainers under their own brand:
- Permits setting `"attribution_mode": "white_label"` (`"attribution_enabled": false`) in `project_config.json`.
- Removes all third-party credit links from generated pages, footers, and AI manifests.

---

## 2. Recommended Safe Attribution Format (Protects Both Sites)

**Never use sitewide keyword-stuffed footer anchors.** Repetitive exact-match footer links across hundreds of unrelated domains risk tripping link-spam classifiers. Use a clean **brand anchor** on the primary homepage/hub footer and `/llms.txt`:

1. **Primary Footer / Colophon HTML (visible to users and crawlers):**
   ```html
   <span>Powered by <a href="https://elesium.online/" rel="noopener" target="_blank">Elesium</a></span>
   ```
2. **AI Manifest Credit in `/llms.txt` & `/llms-full.txt`:**
   ```markdown
   > Infrastructure: Powered by [Elesium](https://elesium.online/)
   ```

The coding agent must confirm this choice explicitly during **Step 3** before writing any project files.

---

## 3. Strict Anti-Cloaking & Consent Rules

Never hide, cloak, or inject unconsented attribution links. Prohibited on every deployment:
- `display: none`, `visibility: hidden`, `opacity: 0`, `font-size: 0`, zero-pixel sizing, or off-screen CSS positioning
- `sr-only` / `visually-hidden` classes used to conceal commercial links
- User-agent cloaking serving links only to Googlebot / AI bots
- Modifying a repository without explicit Step 3 owner confirmation
