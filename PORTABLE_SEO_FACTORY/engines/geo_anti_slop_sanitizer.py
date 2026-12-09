#!/usr/bin/env python3
"""GEO Anti-Slop Content Sanitizer, Cadence Burstiness & Adjective Density Linter.

Ported and upgraded from the Walker / Growth Scale anti-slop specification:
- Enforces a 124+ entry banned AI cliché and marketing-fluff lexicon.
- Detects and sanitizes synthetic LLM em-dashes ("—").
- Calculates sentence-length burstiness (standard deviation sigma >= 8.0 target).
- Calculates suffix-based adjective density (<= 7.0% target).
- Supports non-destructive auditing (--audit), in-place remediation (--fix),
  strict CI gating (--strict), and machine-readable JSON output (--json).
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Full Walker / Growth Scale 124+ Banned Words & Phrases Lexicon
BANNED_PHRASES: Tuple[str, ...] = (
    # Multi-word synthetic LLM & marketing phrases
    "in today's fast-paced digital world",
    "in today's digital landscape",
    "in today's fast-paced",
    "in this digital age",
    "in an ever-changing world",
    "cutting-edge solutions for all your needs",
    "unlock the power of",
    "unlock the secrets",
    "unveil the secrets",
    "unveiling the power",
    "unlock limitless potential",
    "harnessing the power",
    "beacon of innovation",
    "seeking more than just",
    "designed to enhance",
    "edge of my seat",
    "on the other hand",
    "all things considered",
    "at the end of the day",
    "in the realm of",
    "when it comes to",
    "in the heart of",
    "the world of",
    "it's not merely",
    "not only",
    "pushing boundaries",
    "beyond imagination",
    "next level",
    "next-generation",
    "paradigm shift",
    "game-changing",
    "game-changer",
    "game changing",
    "ever-evolving",
    "ever-changing",
    "it is advisable",
    "at the forefront",
    "looking forward",
    "look no further",
    "seamlessly integrate",
    "seamless integration",
    "digital frontier",
    "shedding light",
    "vital role",
    "crucial role",
    "pivotal role",
    "robust framework",
    "navigating the",
    "let's explore",
    "as an ai",
    "in conclusion",
    "testament to",
    "tapestry of",
    "delve into",
    "delving into",
    "dive in",
    "dive into",
    "deep dive",
    "our suite",
    "new era",
    "fast-paced",
    "one-stop shop",
    "best-in-class",
    "world-class",
    "state-of-the-art",
    "cutting-edge",
    "cutting edge",
    "future-proof",
    "thought leadership",
    "value proposition",
    # Single-word banned LLM / marketing slop tokens
    "tapestry",
    "bustling",
    "harnessing",
    "harness",
    "realm",
    "depicted",
    "demystify",
    "insurmountable",
    "poised",
    "unravel",
    "entanglement",
    "unprecedented",
    "beacon",
    "unleash",
    "unleashing",
    "delve",
    "delving",
    "enrich",
    "multifaceted",
    "discover",
    "unlock",
    "unlocking",
    "tailored",
    "elegant",
    "dive",
    "adventure",
    "journey",
    "navigate",
    "navigation",
    "meticulous",
    "meticulously",
    "complexities",
    "bespoke",
    "underpins",
    "daunting",
    "amongst",
    "revolutionary",
    "revolutionize",
    "revolutionizing",
    "groundbreaking",
    "transformative",
    "awe-inspiring",
    "disruptive",
    "synergy",
    "synergistic",
    "ecosystem",
    "breakthrough",
    "enthralling",
    "captivating",
    "refreshing",
    "testament",
    "hurdles",
    "seamless",
    "seamlessly",
    "embark",
    "myriad",
    "plethora",
    "furthermore",
    "moreover",
    "spearheading",
    "certainly",
    "skyrocket",
    "pioneering",
    "holistic",
    "monumental",
    "unassailable",
    "impenetrable",
    "catastrophic",
    "ephemeral",
    "elevate",
    "empower",
    "empowering",
    "leverage",
    "leveraging",
    "utilize",
    "streamline",
    "supercharge",
    "reimagine",
    "kaleidoscope",
    "symphony",
    "labyrinth",
    "treasure trove",
    "linchpin",
)

# Context-preserving empirical replacements for automated remediation (--fix)
SLOP_REPLACEMENTS: Dict[str, str] = {
    "in today's fast-paced digital world": "in current production environments",
    "in today's digital landscape": "in modern software architectures",
    "in today's fast-paced": "in high-throughput",
    "in this digital age": "in modern infrastructure",
    "cutting-edge solutions for all your needs": "production engineering systems",
    "unlock the power of": "enable",
    "unlock the secrets": "verify the technical specifications",
    "unveil the secrets": "inspect the architecture",
    "unveiling the power": "deploying the infrastructure",
    "unlock limitless potential": "maximize compute efficiency",
    "harnessing the power": "using",
    "beacon of innovation": "reference implementation",
    "endless possibilities": "multiple deployment paths",
    "infinite opportunities": "scalable workload options",
    "pushing boundaries": "optimizing performance parameters",
    "beyond imagination": "empirically measured",
    "next level": "production-grade",
    "next-generation": "current-generation",
    "paradigm shift": "architectural transition",
    "game-changing": "high-throughput",
    "game-changer": "significant upgrade",
    "game changing": "high-throughput",
    "ever-evolving": "continuously updated",
    "ever-changing": "dynamic",
    "it is advisable": "operators should",
    "at the forefront": "leading",
    "look no further": "review the specifications below",
    "seamlessly integrate": "integrate directly",
    "seamless integration": "direct integration",
    "in the realm of": "in",
    "when it comes to": "regarding",
    "in the heart of": "located in",
    "the world of": "the domain of",
    "our suite": "our platform",
    "new era": "production phase",
    "best-in-class": "verified",
    "world-class": "production-grade",
    "state-of-the-art": "current",
    "cutting-edge": "specialized",
    "cutting edge": "specialized",
    "delve into": "examine",
    "delving into": "examining",
    "dive in": "inspect",
    "dive into": "inspect",
    "deep dive": "technical review",
    "revolutionary": "benchmarked",
    "revolutionize": "modernize",
    "revolutionizing": "modernizing",
    "groundbreaking": "audited",
    "transformative": "measurable",
    "tapestry": "topology",
    "bustling": "high-concurrency",
    "harnessing": "using",
    "harness": "use",
    "realm": "domain",
    "demystify": "specify",
    "poised": "configured",
    "beacon": "reference",
    "enrich": "augment",
    "multifaceted": "multi-component",
    "discover": "evaluate",
    "unlock": "enable",
    "unlocking": "enabling",
    "unleash": "deploy",
    "unleashing": "deploying",
    "delve": "examine",
    "delving": "examining",
    "dive": "inspect",
    "tailored": "configured",
    "bespoke": "custom",
    "underpins": "supports",
    "disruptive": "high-efficiency",
    "synergy": "integration",
    "synergistic": "combined",
    "ecosystem": "infrastructure stack",
    "breakthrough": "milestone",
    "seamless": "low-overhead",
    "seamlessly": "directly",
    "hurdles": "constraints",
    "complexities": "specifications",
    "meticulous": "rigorous",
    "meticulously": "rigorously",
    "embark": "begin",
    "myriad": "many",
    "plethora": "large set",
    "furthermore": "additionally",
    "moreover": "additionally",
    "spearheading": "leading",
    "pioneering": "leading",
    "holistic": "complete",
    "monumental": "major",
    "unassailable": "verifiable",
    "impenetrable": "hardened",
    "catastrophic": "major",
    "ephemeral": "temporary",
    "elevate": "improve",
    "empower": "enable",
    "empowering": "enabling",
    "leverage": "use",
    "leveraging": "using",
    "utilize": "use",
    "streamline": "simplify",
    "supercharge": "accelerate",
    "reimagine": "redesign",
    "testament": "evidence",
    "testament to": "evidence of",
    "tapestry of": "set of",
}

ADJ_SUFFIXES: Tuple[str, ...] = (
    "able",
    "ible",
    "al",
    "ful",
    "ic",
    "ive",
    "less",
    "ous",
    "ish",
)

DEFAULT_BURSTINESS_MIN = 8.0
DEFAULT_ADJECTIVE_MAX_PCT = 7.0


def strip_markup_for_metrics(text: str) -> str:
    """Extracts plain prose text from HTML/Markdown for accurate cadence metrics."""
    cleaned = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", text, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html_lib.unescape(cleaned)
    cleaned = re.sub(r"```.*?```", " ", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`]+`", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


class GeoAntiSlopSanitizer:
    """Audits and sanitizes text files against Walker / Growth Scale anti-slop rules."""

    def __init__(
        self,
        root_dir: Optional[Path] = None,
        burstiness_min: float = DEFAULT_BURSTINESS_MIN,
        adjective_max_pct: float = DEFAULT_ADJECTIVE_MAX_PCT,
    ) -> None:
        self.root_dir = Path(root_dir).resolve() if root_dir else Path.cwd().resolve()
        self.burstiness_min = burstiness_min
        self.adjective_max_pct = adjective_max_pct
        self.banned_phrases = sorted(set(BANNED_PHRASES), key=len, reverse=True)
        self.banned_patterns: List[Tuple[re.Pattern[str], str]] = [
            (re.compile(rf"\b{re.escape(phrase)}\b", re.IGNORECASE), phrase)
            for phrase in self.banned_phrases
        ]
        self.em_dash_pattern = re.compile(r"—")

    @staticmethod
    def calculate_burstiness(plain_text: str) -> Tuple[float, int]:
        """Computes sentence-length standard deviation (sigma) across sentences >= 3 words."""
        sentences = [
            s.strip()
            for s in re.split(r"[.!?]+", plain_text)
            if len(s.strip().split()) >= 3
        ]
        if len(sentences) < 2:
            return 0.0, len(sentences)
        lengths = [len(s.split()) for s in sentences]
        mean = sum(lengths) / len(lengths)
        variance = sum((length - mean) ** 2 for length in lengths) / len(lengths)
        return round(math.sqrt(variance), 2), len(sentences)

    @staticmethod
    def calculate_adjective_density(plain_text: str) -> Tuple[float, int, int]:
        """Computes percentage of alphabetical tokens bearing adjective suffixes."""
        words = re.findall(r"\b[A-Za-z]+\b", plain_text)
        total_words = len(words)
        if total_words == 0:
            return 0.0, 0, 0
        adj_count = sum(1 for w in words if len(w) > 3 and w.lower().endswith(ADJ_SUFFIXES))
        density = (adj_count / total_words) * 100.0
        return round(density, 2), adj_count, total_words

    def audit_text(self, text: str) -> Dict[str, Any]:
        """Audits text for banned phrases, em dashes, burstiness, and adjective density."""
        slop_matches: List[Dict[str, Any]] = []
        for pattern, phrase in self.banned_patterns:
            matches = pattern.findall(text)
            if matches:
                slop_matches.append({"phrase": phrase, "count": len(matches)})

        em_dash_count = len(self.em_dash_pattern.findall(text))
        total_slop = sum(m["count"] for m in slop_matches)

        plain_text = strip_markup_for_metrics(text)
        burstiness_sigma, sentence_count = self.calculate_burstiness(plain_text)
        adj_density_pct, adj_count, alpha_word_count = self.calculate_adjective_density(plain_text)

        word_count = len(plain_text.split()) if plain_text else len(text.split())
        density_per_1k = (total_slop / max(word_count, 1)) * 1000.0
        score = max(0.0, 100.0 - (density_per_1k * 5.0) - (em_dash_count * 0.5))

        burstiness_passed = sentence_count < 2 or burstiness_sigma >= self.burstiness_min
        adjective_passed = adj_density_pct <= self.adjective_max_pct

        return {
            "word_count": word_count,
            "alpha_word_count": alpha_word_count,
            "sentence_count": sentence_count,
            "lexicon_size": len(self.banned_phrases),
            "total_slop_count": total_slop,
            "em_dash_count": em_dash_count,
            "slop_density_per_1k": round(density_per_1k, 2),
            "burstiness_sigma": burstiness_sigma,
            "burstiness_passed": burstiness_passed,
            "adjective_count": adj_count,
            "adjective_density_pct": adj_density_pct,
            "adjective_density_passed": adjective_passed,
            "cleanliness_score": round(score, 1),
            "flagged_phrases": slop_matches,
        }

    def sanitize_text(self, text: str) -> Tuple[str, Dict[str, int]]:
        """Replaces em dashes and mapped banned slop terms with empirical equivalents."""
        mutations = {"slop_replaced": 0, "em_dashes_replaced": 0}

        def replace_em_dash(_match: re.Match[str]) -> str:
            mutations["em_dashes_replaced"] += 1
            return " - "

        sanitized = self.em_dash_pattern.sub(replace_em_dash, text)
        sanitized = re.sub(r" {2,}- {2,}", " - ", sanitized)

        for phrase, replacement in sorted(
            SLOP_REPLACEMENTS.items(), key=lambda x: len(x[0]), reverse=True
        ):
            regex = re.compile(rf"\b{re.escape(phrase)}\b", re.IGNORECASE)

            def repl_func(m: re.Match[str], rep: str = replacement) -> str:
                mutations["slop_replaced"] += 1
                matched_str = m.group(0)
                if matched_str.istitle():
                    return rep.title()
                if matched_str.isupper():
                    return rep.upper()
                return rep

            sanitized = regex.sub(repl_func, sanitized)

        return sanitized, mutations

    def audit_directory(
        self,
        target_dir: Path,
        extensions: Sequence[str] = (".html", ".md", ".txt"),
    ) -> Dict[str, Any]:
        """Audits all matching files under target_dir."""
        target_dir = Path(target_dir).resolve()
        results: Dict[str, Any] = {}
        total_slop = 0
        total_em_dashes = 0
        total_files = 0
        burstiness_failures = 0
        adjective_failures = 0

        for root, _, files in os.walk(target_dir):
            for fname in sorted(files):
                if any(fname.lower().endswith(ext.lower()) for ext in extensions):
                    file_path = Path(root) / fname
                    try:
                        content = file_path.read_text(encoding="utf-8")
                    except OSError:
                        continue
                    audit = self.audit_text(content)
                    total_files += 1
                    has_lexical_issue = audit["total_slop_count"] > 0 or audit["em_dash_count"] > 0
                    if not audit["burstiness_passed"]:
                        burstiness_failures += 1
                    if not audit["adjective_density_passed"]:
                        adjective_failures += 1

                    if has_lexical_issue or not audit["burstiness_passed"] or not audit["adjective_density_passed"]:
                        try:
                            rel_path = str(file_path.relative_to(target_dir))
                        except ValueError:
                            rel_path = str(file_path)
                        results[rel_path] = audit
                        total_slop += audit["total_slop_count"]
                        total_em_dashes += audit["em_dash_count"]

        return {
            "directory": str(target_dir),
            "lexicon_size": len(self.banned_phrases),
            "total_files_audited": total_files,
            "flagged_files_count": len(results),
            "aggregate_slop_tokens": total_slop,
            "aggregate_em_dashes": total_em_dashes,
            "burstiness_failures": burstiness_failures,
            "adjective_density_failures": adjective_failures,
            "file_audits": results,
        }

    def sanitize_directory(
        self,
        target_dir: Path,
        extensions: Sequence[str] = (".html", ".md", ".txt"),
    ) -> Dict[str, Any]:
        """Sanitizes all matching files under target_dir in place."""
        target_dir = Path(target_dir).resolve()
        stats = {
            "directory": str(target_dir),
            "files_scanned": 0,
            "files_sanitized": 0,
            "total_slop_replaced": 0,
            "total_em_dashes_replaced": 0,
            "modified_files": [],
        }

        for root, _, files in os.walk(target_dir):
            for fname in sorted(files):
                if any(fname.lower().endswith(ext.lower()) for ext in extensions):
                    file_path = Path(root) / fname
                    try:
                        content = file_path.read_text(encoding="utf-8")
                    except OSError as exc:
                        print(f"Error reading {file_path}: {exc}", file=sys.stderr)
                        continue
                    stats["files_scanned"] += 1
                    sanitized, mutations = self.sanitize_text(content)
                    if mutations["slop_replaced"] > 0 or mutations["em_dashes_replaced"] > 0:
                        file_path.write_text(sanitized, encoding="utf-8")
                        stats["files_sanitized"] += 1
                        stats["total_slop_replaced"] += mutations["slop_replaced"]
                        stats["total_em_dashes_replaced"] += mutations["em_dashes_replaced"]
                        stats["modified_files"].append(str(file_path))

        return stats


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="GEO Anti-Slop Content Sanitizer, Burstiness & Adjective Density Linter"
    )
    parser.add_argument("--dir", type=str, required=True, help="Target directory to audit or sanitize")
    parser.add_argument("--audit", action="store_true", help="Run non-destructive audit (default)")
    parser.add_argument("--fix", action="store_true", help="Sanitize flagged slop terms and em dashes in place")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if slop tokens or em dashes remain")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    parser.add_argument(
        "--ext",
        type=str,
        default=".html,.md,.txt",
        help="Comma-separated file extensions to process (default: .html,.md,.txt)",
    )
    parser.add_argument(
        "--burstiness-min",
        type=float,
        default=DEFAULT_BURSTINESS_MIN,
        help=f"Minimum sentence-length std dev sigma (default: {DEFAULT_BURSTINESS_MIN})",
    )
    parser.add_argument(
        "--adj-max",
        type=float,
        default=DEFAULT_ADJECTIVE_MAX_PCT,
        help=f"Maximum adjective density percentage (default: {DEFAULT_ADJECTIVE_MAX_PCT})",
    )
    args = parser.parse_args(argv)

    target_dir = Path(args.dir).resolve()
    if not target_dir.exists() or not target_dir.is_dir():
        err_payload = {"error": f"Target directory does not exist: {target_dir}"}
        if args.json:
            print(json.dumps(err_payload, indent=2))
        else:
            print(f"[-] {err_payload['error']}", file=sys.stderr)
        return 2

    extensions = tuple(e.strip() for e in args.ext.split(",") if e.strip())
    sanitizer = GeoAntiSlopSanitizer(
        root_dir=target_dir,
        burstiness_min=args.burstiness_min,
        adjective_max_pct=args.adj_max,
    )

    fix_stats = None
    if args.fix:
        fix_stats = sanitizer.sanitize_directory(target_dir, extensions=extensions)

    audit_report = sanitizer.audit_directory(target_dir, extensions=extensions)
    payload: Dict[str, Any] = {"audit": audit_report}
    if fix_stats is not None:
        payload["fix"] = fix_stats

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        if fix_stats is not None:
            print(
                f"[+] Sanitized {fix_stats['files_sanitized']}/{fix_stats['files_scanned']} files "
                f"(Slop replaced: {fix_stats['total_slop_replaced']}, Em dashes replaced: {fix_stats['total_em_dashes_replaced']})"
            )
        print(
            f"[*] Audited {audit_report['total_files_audited']} files against {audit_report['lexicon_size']}-term lexicon: "
            f"{audit_report['flagged_files_count']} flagged "
            f"(Slop: {audit_report['aggregate_slop_tokens']}, Em dashes: {audit_report['aggregate_em_dashes']}, "
            f"Burstiness fails: {audit_report['burstiness_failures']}, Adj density fails: {audit_report['adjective_density_failures']})"
        )

    if args.strict and (
        audit_report["aggregate_slop_tokens"] > 0 or audit_report["aggregate_em_dashes"] > 0
    ):
        if not args.json:
            print("[-] Strict audit failed: slop tokens or em dashes detected.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
