#!/usr/bin/env python3
"""
multi_channel_repurposer.py - 7-Channel Campaign Atomization Engine (v3.0)

Transforms any single Markdown pillar page, solution article, or case study into
a ready-to-edit 7-channel agency distribution kit:
  1. LinkedIn Founder Post + 6-Slide Carousel Outline
  2. X / Twitter 6-Post Thread
  3. 45-Second Short-Form Video / Reel / YouTube Short Script (Hook -> Tension -> Payoff -> CTA)
  4. Email Newsletter Broadcast (Subject Lines + Preview Text + Body)
  5. Reddit-Native Discussion Draft (Helpful, zero-spam, disclosure-first)
  6. Medium / Dev.to Canonical Syndication Header & Draft (`canonical_url` preserved!)
  7. AP-Style Press Release Skeleton

Usage:
  python3 engines/multi_channel_repurposer.py --input article.md --brand "Acme Cloud" --url https://acme-cloud.example/guides/finops/ --out-dir dist/repurpose --json
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def extract_title_and_points(md_text: str) -> tuple[str, List[str]]:
    title = "Key Insights"
    points: List[str] = []
    for raw in md_text.splitlines():
        s = raw.strip()
        if s.startswith("# ") and title == "Key Insights":
            title = s[2:].strip()
        elif s.startswith(("## ", "### ", "- ", "* ")):
            cleaned = re.sub(r"^(?:#+|-|\*)\s+", "", s).strip()
            if len(cleaned) >= 15:
                points.append(cleaned)
    if not points:
        sents = [p.strip() for p in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", md_text)) if len(p.strip()) > 30]
        points = sents[:6]
    return title, points[:8]


def build_pack(title: str, points: List[str], brand: str, url: str) -> Dict[str, str]:
    p1 = points[0] if len(points) > 0 else "Most teams waste budget optimizing symptoms instead of root bottlenecks."
    p2 = points[1] if len(points) > 1 else "Fix technical hygiene and measurement before scaling traffic spend."
    p3 = points[2] if len(points) > 2 else "Transparent trade-offs beat bloated sales decks for enterprise buyers."
    p4 = points[3] if len(points) > 3 else "Automate repetitive checks inside CI so regressions never reach production."
    today = datetime.date.today().strftime("%B %d, %Y")

    linkedin = f"""Most teams get "{title}" backwards.

Here is what actually moves revenue (without bloated playbooks):

1. {p1}
2. {p2}
3. {p3}
4. {p4}

We wrote up the exact checklist, trade-offs, and implementation steps at {brand}.

Full breakdown: {url}

Which of those 4 is currently slowing your team down?

---
### 6-Slide Carousel Outline
- Slide 1 (Cover): {title} — The Practical Breakdown
- Slide 2: Why the old approach breaks -> {p1}
- Slide 3: Step 1 -> {p2}
- Slide 4: Step 2 -> {p3}
- Slide 5: Step 3 -> {p4}
- Slide 6 (CTA): Full template & checklist -> {url}
"""

    x_thread = f"""1/ {title} — a plain-English breakdown from our live audits at {brand}:

2/ First mistake: {p1}

3/ Fix #1: {p2}

4/ Fix #2: {p3}

5/ Fix #3: {p4}

6/ Full guide, matrix, and checklist (no email gate): {url}
"""

    video = f"""# 45-Second Short-Form Video Script (YouTube Shorts / Reels / TikTok / LinkedIn Video)
- **0:00–0:03 (Visual Pattern Interrupt Hook):** "Stop doing {title.lower()} the slow way — here are 3 fixes."
- **0:03–0:15 (Beat 1 — Diagnosis):** "{p1}"
- **0:15–0:27 (Beat 2 — Concrete Mechanism):** "{p2}"
- **0:27–0:37 (Beat 3 — Honest Proof/Trade-Off):** "{p3}"
- **0:37–0:45 (CTA):** "Link to the complete checklist is pinned below at {url}."
- **On-Screen Captions:** High-contrast bold phrases, 3-5 words per beat, cut every 2.5 seconds.
"""

    newsletter = f"""Subject A: The 3-step fix for {title}
Subject B: Why most teams leak budget on {title.split(':')[0][:32]}
Preview Text: Concrete checklist, zero fluff, ready to run today.

Hi {{first_name}},

Quick practical note this week on **{title}**:

- **{p1}**
- **{p2}**
- **{p3}**

We published the complete specification and comparison matrix here:
{url}

Reply directly if you want us to run a fast diagnostic on your stack.

Best,
{brand}
"""

    reddit = f"""# Reddit-Native Discussion Draft (Value-First, Zero Hard Pitch)
Title: What actually worked (and didn't) when we audited {title.lower()}

Posting a practical breakdown in case it saves anyone else time:

1. {p1}
2. {p2}
3. {p3}
4. {p4}

Curious what other operators here are seeing right now — especially where automation still breaks down and needs human review.

*(Disclosure: I work on {brand}; happy to share the raw checklist here in comments without dropping links unless asked.)*
"""

    syndication = f"""---
title: "{title}"
published: true
canonical_url: {url}
tags: marketing, seo, growth, strategy
---

> *Originally published at [{brand}]({url}).*

# {title}

{chr(10).join(f'- {pt}' for pt in points)}

Read the complete interactive specification and full checklist on [{brand}]({url}).
"""

    press = f"""FOR IMMEDIATE RELEASE — {today}

{brand} Releases Practical Benchmark & Execution Guide: "{title}"

{brand} today published a new technical guide detailing practical steps for {title.lower()}.

Key highlights include:
- {p1}
- {p2}
- {p3}

The complete resource is publicly available at {url}.

Media Contact: [Press Name] | [press@domain.example]
"""

    return {
        "01_linkedin_and_carousel.md": linkedin,
        "02_x_thread.md": x_thread,
        "03_short_video_script_45s.md": video,
        "04_newsletter_email.md": newsletter,
        "05_reddit_native_draft.md": reddit,
        "06_medium_devto_canonical_syndication.md": syndication,
        "07_ap_press_release.md": press,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="7-Channel Multi-Platform Content Repurposer")
    parser.add_argument("--input", type=Path, required=True, help="Source Markdown or text file")
    parser.add_argument("--brand", required=True)
    parser.add_argument("--url", required=True, help="Canonical source URL")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    md_text = args.input.read_text(encoding="utf-8", errors="replace")
    title, points = extract_title_and_points(md_text)
    pack = build_pack(title, points, args.brand, args.url)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    written: List[str] = []
    for fname, body in pack.items():
        p = args.out_dir / fname
        p.write_text(body, encoding="utf-8")
        written.append(str(p))

    summary = {"title": title, "channels_generated": len(written), "files": written}
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"[REPURPOSER] Generated {len(written)} channel drafts for '{title}' -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
