#!/usr/bin/env python3
"""Self-contained GTM Research Agent — demonstrates multi-step agent pipeline.

Usage:
    python code/research_agent.py --company "Meridian Capital Partners" --demo
    python code/research_agent.py --company "Meridian Capital" --demo --dry-run
"""

from __future__ import annotations
import argparse
import json
import sys
from datetime import datetime, timezone


def search_web(company: str) -> list[dict]:
    """Step 1: Search web for news, funding, exec changes."""
    results_map = {
        "meridian capital": [
            {"type": "funding", "title": f"{company} Raises $42M Series B", "source": "TechCrunch", "date": "2026-05-15",
             "detail": "Led by Accel. Funds earmarked for GTM expansion and product development."},
            {"type": "exec_change", "title": f"{company} Hires Sarah Chen as CFO", "source": "LinkedIn", "date": "2026-04-18",
             "detail": "Former Blackstone VP. Signal: new CFO reviews vendor contracts in first 90 days."},
            {"type": "hiring", "title": f"{company} Hiring VP of Operations", "source": "LinkedIn Jobs", "date": "2026-05-28",
             "detail": "Scale-up hire. Suggests operational infrastructure investment."},
        ],
        "apex analytics": [
            {"type": "funding", "title": "Apex Analytics Raises $12M Series A", "source": "Crunchbase", "date": "2026-04-01",
             "detail": "Seed-stage analytics firm scaling GTM and engineering teams."},
            {"type": "hiring", "title": "Apex Analytics Hiring Head of Sales", "source": "LinkedIn Jobs", "date": "2026-05-10",
             "detail": "First dedicated sales leader. Building outbound function from scratch."},
        ],
    }
    key = company.lower().strip()
    for k, v in results_map.items():
        if k in key or key in k:
            return v
    return []


def score_signals(signals: list[dict]) -> dict:
    """Step 2: Score signals by type weight and recency."""
    type_weights = {"funding": 3.0, "exec_change": 2.5, "hiring": 2.0, "tech_adoption": 1.5}

    def recency_boost(date_str: str) -> float:
        """Calculate recency multiplier based on days ago."""
        try:
            dt = datetime.fromisoformat(date_str)
            days = (datetime.now() - dt).days
            if days <= 7: return 2.0
            elif days <= 30: return 1.5
            elif days <= 60: return 1.2
            elif days <= 90: return 1.0
            else: return 0.5
        except: return 1.0

    scores = []
    raw = 0
    for s in signals:
        weight = type_weights.get(s["type"], 1.0)
        boost = recency_boost(s["date"])
        final = weight * boost * 20
        scores.append({"signal": s["title"], "type": s["type"], "weight": weight, "recency_boost": boost, "score": round(final)})
        raw += final

    total = min(100, int(raw / len(signals))) if signals else 0
    label = "HIGH" if total >= 50 else ("MEDIUM" if total >= 20 else "LOW")
    return {"total_score": total, "engagement_label": label, "signals_scored": scores}


def generate_brief(company: str, signals: list[dict], score: dict) -> dict:
    """Step 3: Generate structured account brief."""
    return {
        "company": company,
        "icp_score": score["total_score"],
        "engagement": score["engagement_label"],
        "signals_found": len(signals),
        "top_signals": [{"title": s["title"], "source": s["source"]} for s in signals[:3]],
        "recommended_angle": "Operations efficiency play — post-funding companies invest in infrastructure. New CFO is a natural entry point." if score["total_score"] >= 50 else "Monitor — insufficient signal strength for outbound.",
    }


def generate_email(company: str, brief: dict) -> dict:
    """Step 4: Draft personalized outreach email."""
    has_funding = any(s["type"] == "funding" for s in brief.get("top_signals", []))
    return {
        "subject": f"Thoughts on scaling {company}'s operations" if not has_funding else f"Congrats on the {company} growth — quick thought on ops",
        "greeting": "Hi {{contact_name}},",
        "body": f"I noticed {company} has been making moves — the recent momentum is exciting. Many firms at your stage find that manual processes don't scale as AUM grows. We help teams automate fund administration workflows so your team focuses on investments, not spreadsheets.\n\nWould you be open to a 15-min conversation to see if this is relevant?",
    }


def run_pipeline(company: str, demo: bool = False) -> dict:
    """Run the full research pipeline: search → score → brief → email."""
    result = {"company": company, "pipeline_steps": {}}

    if demo: print(f"\n  Step 1/4: Searching web for {company}...")
    signals = search_web(company)
    result["pipeline_steps"]["1_search"] = {"signals_found": len(signals), "signals": signals}
    if demo: print(f"    Found {len(signals)} signals")

    if demo: print(f"  Step 2/4: Scoring signals...")
    score = score_signals(signals)
    result["pipeline_steps"]["2_scoring"] = score
    if demo: print(f"    ICP Score: {score['total_score']}/100 ({score['engagement_label']})")

    if demo: print(f"  Step 3/4: Generating brief...")
    brief = generate_brief(company, signals, score)
    result["pipeline_steps"]["3_brief"] = brief
    if demo: print(f"    Angle: {brief['recommended_angle'][:60]}...")

    if demo: print(f"  Step 4/4: Drafting email...")
    brief_with_signals = {**brief, "top_signals": signals[:3]}
    email = generate_email(company, brief_with_signals)
    result["pipeline_steps"]["4_email"] = email
    if demo: print(f"    Subject: {email['subject']}")

    result["output"] = {"brief": brief, "email": email}
    return result


def format_demo_output(data: dict) -> str:
    """Format pipeline output as readable console summary."""
    s = data["pipeline_steps"]
    score = s["2_scoring"]
    brief = s["3_brief"]
    email = s["4_email"]
    company = data["company"]

    lines = [
        f"\n  {company}",
        f"  {'=' * 50}",
        f"  ICP Fit Score:  {score['total_score']}/100  ({score['engagement_label']})",
        f"  Signals Found:  {s['1_search']['signals_found']}",
        f"",
        f"  Top Signals:",
    ]
    for sig in s["1_search"]["signals"][:3]:
        lines.append(f"    => {sig['title']}")
        lines.append(f"       {sig['detail'][:80]}")
    lines.extend([
        f"",
        f"  Recommended Angle:",
        f"    {brief['recommended_angle']}",
        f"",
        f"  Draft Email:",
        f"    Subject: {email['subject']}",
        f"    {email['body'][:100]}...",
        f"  {'=' * 50}",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="GTM Research Agent — Self-Contained Demo")
    parser.add_argument("--company", required=True)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    data = run_pipeline(args.company, demo=args.demo or args.dry_run)
    
    if args.dry_run:
        print("[dry-run] No files written.")
    
    print(format_demo_output(data))

    if args.dry_run:
        print("\n  Full JSON output:")
        print(json.dumps(data, indent=2, default=str))


if __name__ == "__main__":
    main()
