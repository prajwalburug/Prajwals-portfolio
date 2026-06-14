#!/usr/bin/env python3
"""Multi-Step Agent Pipeline — demonstrates structured chain handoff between agents.

Simulates a 2-agent workflow:
  Agent 1: Research account (search + enrich)
  Agent 2: Score deal (MEDDIC analysis + health scoring)
  Handoff: Structured JSON, no prose re-parsing

Usage:
    python code/agent_orchestrator.py --company "Meridian Capital" --demo
"""

from __future__ import annotations
import argparse
import json
import random
from datetime import datetime, timezone


MEDDIC_DIMENSIONS = ["metrics", "economic_buyer", "decision_criteria", "decision_process", "identified_pain", "champion"]


# ── Agent 1: Account Research ──

def agent1_research(company: str) -> dict:
    """Research account and return structured output."""
    results = {
        "meridian capital": {
            "company": "Meridian Capital Partners",
            "industry": "Financial Services",
            "headcount": 320,
            "revenue_range": "$50-100M",
            "funding": "Series B ($42M)",
            "tech_stack": ["Salesforce", "Excel", "Slack"],
            "icp_score": 87,
            "signals": ["New CFO Sarah Chen (ex-Blackstone)", "VP Operations hiring", "Series B closed"],
        },
        "apex analytics": {
            "company": "Apex Analytics",
            "industry": "B2B SaaS",
            "headcount": 85,
            "revenue_range": "$5-10M",
            "funding": "Series A ($12M)",
            "tech_stack": ["HubSpot", "Mixpanel", "Notion"],
            "icp_score": 62,
            "signals": ["Hiring first Head of Sales", "Series A closed Q2"],
        },
    }
    key = company.lower().strip()
    for k, v in results.items():
        if k in key or key in k:
            return v
    return {"company": company, "icp_score": 50, "signals": [], "error": "company_not_found"}


# ── Agent 2: Deal Intelligence ──

def agent2_score_deal(research_output: dict, meddic_input: dict | None = None) -> dict:
    """Score deal using research from Agent 1 and MEDDIC input."""
    scores = meddic_input or {
        "metrics": random.randint(3, 8),
        "economic_buyer": random.randint(2, 7),
        "decision_criteria": random.randint(4, 8),
        "decision_process": random.randint(2, 6),
        "identified_pain": random.randint(5, 9),
        "champion": random.randint(4, 8),
    }

    completeness = int(sum(scores.values()) / 60 * 100)
    gaps = [k for k, v in scores.items() if v < 5]
    top_gap = gaps[0] if gaps else None

    nba_map = {
        "economic_buyer": {"action": "EB intro call",
                           "text": f"Ask champion to arrange EB intro within 7 days. Missing EB is #1 deal killer."},
        "champion": {"action": "Develop champion",
                     "text": "No internal advocate means no path to close. Identify executive sponsor."},
        "decision_process": {"action": "Map procurement",
                             "text": "Ask champion to walk through procurement steps. Write down names and stages."},
        "identified_pain": {"action": "Quantify pain",
                            "text": "Convert problem statements into dollar figures. Use hourly cost calculations."},
        "metrics": {"action": "Build ROI doc",
                    "text": "Deliver structured ROI document with payback period and dollar impact."},
        "decision_criteria": {"action": "Define criteria",
                              "text": "Ask champion to write top 3 evaluation criteria. Solve for the right problem."},
    }
    nba = nba_map.get(top_gap, {"action": "Progress deal", "text": "No critical gaps detected. Continue advancing."})

    warnings = []
    if completeness < 50:
        warnings.append("MEDDIC completeness below 50% — qualification gaps need attention")
    if research_output.get("icp_score", 50) < 60:
        warnings.append(f"ICP score ({research_output['icp_score']}/100) below threshold")

    return {
        "company": research_output["company"],
        "health_score": completeness,
        "health_label": "healthy" if completeness >= 80 else ("at_risk" if completeness >= 50 else "critical"),
        "meddic_scores": scores,
        "meddic_completeness": completeness,
        "gaps": gaps,
        "top_gap": top_gap,
        "nba_action": nba["action"],
        "nba_text": nba["text"],
        "warnings": warnings,
        "scored_at": datetime.now(timezone.utc).isoformat(),
    }


def chain_handoff(agent2_output: dict) -> dict:
    """Structured handoff to Agent 3. Typed fields only — no prose re-parsing."""
    return {
        "source_agent": "agent2_deal_intel",
        "target_agent": "agent3_next_actions",
        "handoff_type": "deal_scored",
        "company": agent2_output["company"],
        "health_score": agent2_output["health_score"],
        "health_label": agent2_output["health_label"],
        "meddic_completeness": agent2_output["meddic_completeness"],
        "gaps": agent2_output["gaps"],
        "top_gap": agent2_output["top_gap"],
        "nba_action": agent2_output["nba_action"],
        "nba_text": agent2_output["nba_text"],
        "warnings": agent2_output["warnings"],
        "scored_at": agent2_output["scored_at"],
    }


def run_pipeline(company: str, demo: bool = False) -> dict:
    """Orchestrate 2-agent pipeline with structured handoff."""
    result = {"pipeline": [], "handoff": None}

    if demo: print(f"\n  Agent 1: Researching {company}...")
    research = agent1_research(company)
    result["pipeline"].append({"agent": "agent1_research", "output": research})
    if demo:
        print(f"    ICP: {research['icp_score']}/100 | Signals: {len(research.get('signals', []))}")

    if demo: print(f"  Agent 2: Scoring deal...")
    meddic_input = None if "error" not in research else {"metrics": 3, "economic_buyer": 2,
                                                          "decision_criteria": 5, "decision_process": 2,
                                                          "identified_pain": 6, "champion": 4}
    deal_score = agent2_score_deal(research, meddic_input)
    result["pipeline"].append({"agent": "agent2_deal_score", "output": deal_score})
    if demo:
        print(f"    Health: {deal_score['health_score']}/100 ({deal_score['health_label']})")
        print(f"    Gaps: {deal_score['gaps']}")
        print(f"    NBA: {deal_score['nba_text']}")

    if demo: print(f"  Handoff: Building Agent 3 payload...")
    handoff = chain_handoff(deal_score)
    result["handoff"] = handoff
    if demo:
        print(f"    -> Agent 3 receives: {len(handoff)} typed fields, no prose re-parsing")

    return result


def main():
    parser = argparse.ArgumentParser(description="Multi-Step Agent Pipeline Demo")
    parser.add_argument("--company", default="Meridian Capital")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    data = run_pipeline(args.company, demo=True)
    
    print(f"\n  Pipeline Complete")
    print(f"  Agents: {len(data['pipeline'])}")
    print(f"  Handoff fields: {len(data['handoff'])}")
    
    if args.demo:
        print(f"\n  Handoff Payload:")
        print(json.dumps(data["handoff"], indent=4))

    return data


if __name__ == "__main__":
    main()
