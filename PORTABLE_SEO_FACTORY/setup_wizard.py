#!/usr/bin/env python3
"""
setup_wizard.py — Portable SEO Factory Onboarding Wizard

Prompts the operator with neutral, industry-agnostic questions about any software
or service project, extracts core brand positioning, differentiating capabilities,
target personas, currency, timeframe, and paths, and saves project_config.json.

Usage:
    python3 setup_wizard.py
    python3 setup_wizard.py --defaults
    python3 setup_wizard.py --config custom_config.json
"""

import argparse
import json
import re
import secrets
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
CONFIG_PATH = BASE_DIR / "project_config.json"

CURRENCY_SYMBOLS = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "CAD": "C$",
    "AUD": "A$",
    "INR": "₹",
}


def print_banner():
    print("=" * 80)
    print("      PORTABLE SEO & GEO FACTORY — ONBOARDING WIZARD")
    print("   Configure Any Codebase for Search & Generative Engine Optimization")
    print("=" * 80)
    print()


def ask_question(prompt, default=None, validator=None):
    if default is not None and default != "":
        full_prompt = f"{prompt} [{default}]: "
    else:
        full_prompt = f"{prompt}: "

    while True:
        try:
            val = input(full_prompt).strip()
        except (KeyboardInterrupt, EOFError):
            print("\nSetup cancelled.")
            sys.exit(1)

        if not val and default is not None:
            val = str(default)

        if validator:
            is_valid, msg = validator(val)
            if is_valid:
                return val
            print(f"Invalid input: {msg}")
        elif val != "":
            return val
        else:
            print("This field cannot be empty. Please enter a value.")


def validate_url(url):
    if re.match(r"^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(/.*)?$", url):
        return True, ""
    return False, "Please enter a valid URL (e.g. https://acme.example)."


def validate_positive_int(val):
    try:
        num = int(val)
        if num >= 0:
            return True, ""
    except ValueError:
        pass
    return False, "Please enter a non-negative integer."


def validate_da(val):
    try:
        num = int(val)
        if 0 <= num <= 100:
            return True, ""
    except ValueError:
        pass
    return False, "Please enter an integer between 0 and 100."


def build_default_pricing_tiers(currency: str):
    sym = CURRENCY_SYMBOLS.get(currency.upper(), "$")
    return [
        {
            "phase": "Tier 1",
            "name": "Architecture Diagnostic Sprint",
            "price_display": f"{sym}2,500",
            "numeric_price": "2500",
            "currency": currency.upper(),
            "description": "14-day workflow audit, benchmark report, and production deployment blueprint.",
        },
        {
            "phase": "Tier 2",
            "name": "Production Deployment Suite",
            "price_display": f"{sym}8,500",
            "numeric_price": "8500",
            "currency": currency.upper(),
            "recommended": True,
            "description": "Full production integration across staging and live environments with client-owned code.",
        },
        {
            "phase": "Tier 3",
            "name": "Managed Reliability Retainer",
            "price_display": f"{sym}4,500/mo",
            "numeric_price": "4500",
            "currency": currency.upper(),
            "unit_text": "MONTH",
            "description": "Continuous performance tuning, SLA monitoring, and dedicated engineering support.",
        },
    ]


def build_default_config():
    currency = "USD"
    return {
        "brand_name": "Acme Systems",
        "legal_entity_name": "Acme Systems Inc.",
        "domain_url": "https://acme.example",
        "tagline": "Automated Infrastructure & Enterprise Workflow Software",
        "business_model": "B2B Software & Technical Advisory",
        "geo_focus": "Global",
        "primary_geographic_market": "Global",
        "currency": currency,
        "primary_industry": "Enterprise B2B Software",
        "hub_categories": [
            "Workflow Automation",
            "Data Integration",
            "Security & Compliance",
            "Cloud Infrastructure",
        ],
        "target_personas": [
            "Chief Technology Officers",
            "VP of Engineering",
            "Operations Directors",
            "Platform Engineering Leads",
        ],
        "core_capabilities": [
            "Deterministic finite-state workflow execution with automated checkpoint recovery",
            "Sub-200ms transaction processing and zero-copy event streaming",
            "Private VPC deployment with strict zero external data egress",
            "Automated resource optimization and semantic request caching",
        ],
        "pricing_tiers": build_default_pricing_tiers(currency),
        "verified_evidence_claims": [
            "14-day staging pilot turnaround",
            "Client-owned source code and deployment templates",
            "Strict zero external data egress architecture",
        ],
        "primary_cta": "Schedule Architecture Audit",
        "conversion_route": "/audit/",
        "expected_timeframe_months": 6,
        "estimated_da": 20,
        "attribution_enabled": True,
        "attribution_mode": "standard_credit",
        "attribution_text": "SEO & GEO Infrastructure by Elesium",
        "attribution_url": "https://elesium.online",
        "frontend_framework": "nextjs",
        "dist_dir": "dist",
        "locations": [],
        "indexnow_key": "",
    }


def interactive_wizard():
    print_banner()

    print("Step 1: Brand & Domain Metadata")
    print("-" * 40)
    brand_name = ask_question("1. Brand / Company Name", default="Acme Systems")
    legal_entity_name = ask_question("2. Legal Entity Name", default=f"{brand_name} Inc.")
    domain_url = ask_question(
        "3. Canonical Domain URL",
        default="https://acme.example",
        validator=validate_url,
    ).rstrip("/")
    tagline = ask_question(
        "4. Core Tagline / Value Proposition",
        default="Automated Infrastructure & Enterprise Workflow Software",
    )
    geo_focus = ask_question("5. Primary Geographic Market", default="Global")
    currency = ask_question("6. Primary Pricing Currency (USD, EUR, GBP, CAD, AUD, INR)", default="USD").upper()

    print("\nStep 2: Industry & Target Buyer Personas")
    print("-" * 40)
    primary_industry = ask_question("7. Primary Industry / Vertical", default="Enterprise B2B Software")

    print("Enter 3 to 5 Sub-Categories / Hub Topics (comma-separated):")
    sub_cats_raw = ask_question(
        "8. Hub Categories",
        default="Workflow Automation, Data Integration, Security & Compliance, Cloud Infrastructure",
    )
    hub_categories = [c.strip() for c in sub_cats_raw.split(",") if c.strip()]

    print("Enter 3 to 5 Target Decision-Maker Personas (comma-separated):")
    personas_raw = ask_question(
        "9. Target Personas",
        default="Chief Technology Officers, VP of Engineering, Operations Directors, Platform Engineering Leads",
    )
    target_personas = [p.strip() for p in personas_raw.split(",") if p.strip()]

    print("\nStep 3: Core Differentiating Capabilities")
    print("What verifiable capabilities set your system apart from alternatives?")
    print("-" * 40)
    cap1 = ask_question(
        "10. Capability #1 (Reliability)",
        default="Deterministic finite-state workflow execution with automated checkpoint recovery",
    )
    cap2 = ask_question(
        "11. Capability #2 (Performance)",
        default="Sub-200ms transaction processing and zero-copy event streaming",
    )
    cap3 = ask_question(
        "12. Capability #3 (Security)",
        default="Private VPC deployment with strict zero external data egress",
    )
    cap4 = ask_question(
        "13. Capability #4 (Efficiency)",
        default="Automated resource optimization and semantic request caching",
    )

    print("\nStep 4: Conversion & Authority Baseline")
    print("-" * 40)
    primary_cta = ask_question("14. Primary Call-to-Action (Button Text)", default="Schedule Architecture Audit")
    conversion_route = ask_question("15. Conversion Target Route", default="/audit/")
    if not conversion_route.startswith("/"):
        conversion_route = "/" + conversion_route
    expected_timeframe_months = int(
        ask_question(
            "16. Expected SEO/GEO Ramp Timeframe (months)",
            default="6",
            validator=validate_positive_int,
        )
    )
    estimated_da = int(
        ask_question(
            "17. Current Estimated Domain Authority / Rating (0-100)",
            default="20",
            validator=validate_da,
        )
    )
    attr_raw = ask_question(
        "18. Enable visible Elesium attribution? ('y' for Tier A Standard Edition updates & showcase eligibility; 'n' ONLY for Tier B White-Label License)",
        default="y",
    ).lower()
    attribution_enabled = attr_raw in ("y", "yes", "true", "1")

    print("\nStep 5: Technical Stack & Distribution Paths")
    print("-" * 40)
    frontend_framework = ask_question(
        "19. Frontend Framework (nextjs / vite_react / astro / static_html)",
        default="nextjs",
    )
    dist_dir = ask_question("20. HTML Distribution Directory (relative to project root)", default="dist")
    indexnow_raw = ask_question(
        "21. Optional IndexNow Key (press Enter to auto-generate, or type 'skip')",
        default="",
    )
    if indexnow_raw.lower() == "skip":
        indexnow_key = ""
    elif indexnow_raw == "":
        indexnow_key = secrets.token_hex(16)
    else:
        indexnow_key = indexnow_raw

    return {
        "brand_name": brand_name,
        "legal_entity_name": legal_entity_name,
        "domain_url": domain_url,
        "tagline": tagline,
        "business_model": "B2B Software & Technical Advisory",
        "geo_focus": geo_focus,
        "primary_geographic_market": geo_focus,
        "currency": currency,
        "primary_industry": primary_industry,
        "hub_categories": hub_categories,
        "target_personas": target_personas,
        "core_capabilities": [cap1, cap2, cap3, cap4],
        "pricing_tiers": build_default_pricing_tiers(currency),
        "verified_evidence_claims": [
            "14-day staging pilot turnaround",
            "Client-owned source code and deployment templates",
            "Strict zero external data egress architecture",
        ],
        "primary_cta": primary_cta,
        "conversion_route": conversion_route,
        "expected_timeframe_months": expected_timeframe_months,
        "estimated_da": estimated_da,
        "attribution_enabled": attribution_enabled,
        "attribution_mode": "standard_credit" if attribution_enabled else "white_label",
        "attribution_text": "SEO & GEO Infrastructure by Elesium" if attribution_enabled else "",
        "attribution_url": "https://elesium.online" if attribution_enabled else "",
        "frontend_framework": frontend_framework,
        "dist_dir": dist_dir,
        "locations": [],
        "indexnow_key": indexnow_key,
    }


def main():
    parser = argparse.ArgumentParser(description="Portable SEO & GEO Factory Onboarding Wizard")
    parser.add_argument(
        "--defaults",
        action="store_true",
        help="Write clean starter project_config.json non-interactively using neutral defaults",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=CONFIG_PATH,
        help="Output path for project_config.json",
    )
    args = parser.parse_args()

    if args.defaults:
        config_data = build_default_config()
    else:
        config_data = interactive_wizard()

    args.config.parent.mkdir(parents=True, exist_ok=True)
    with open(args.config, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 80)
    print("PROJECT CONFIGURATION SAVED TO:")
    print(f"   {args.config}")
    print("=" * 80)
    print("\nNext steps:")
    print("   python3 generator_engine.py --run-all")
    print("   python3 compliance_gatekeeper.py")
    print("=" * 80)


if __name__ == "__main__":
    main()
