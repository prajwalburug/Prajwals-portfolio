"""
HubSpot Revenue Infrastructure — Self-Contained Demo

Simulates the full lead lifecycle:
  1. Lead ingestion (10 synthetic leads with varied attributes)
  2. AI lead scoring (ICP fit, intent, engagement, enrichment)
  3. Routing rule evaluation
  4. Owner assignment
  5. Pipeline logging
  6. Summary report

Usage:
    python code/hubspot_mock.py            # Full run
    python code/hubspot_mock.py --demo     # Same, with clear labels
    python code/hubspot_mock.py --dry-run  # Parse rules only, no execution
"""

import json
import random
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone, timedelta
from typing import Optional


# ── Data Structures ──────────────────────────────────────────────────────────

@dataclass
class LeadContext:
    contact_id: int
    name: str
    company: str
    company_size: int
    industry: str
    role: str
    title: str
    source: str
    intent_signal: str          # high, medium, low, none
    email_opened: bool
    email_clicked: bool
    page_visited: str
    visit_count: int
    is_funded: bool
    funding_amount: Optional[int]
    relevant_tech_stack: bool
    hiring_relevant: bool
    score: int = 0              # computed
    company_tier: str = ""      # computed
    is_buyer_role: bool = False # computed
    pipeline: str = ""          # computed
    owner_type: str = ""        # computed
    owner_name: str = ""        # computed
    rule_name: str = ""         # computed

    def __post_init__(self):
        self.is_buyer_role = self.role in ("c-level", "vp", "director")
        self.company_tier = self._calc_tier()

    def _calc_tier(self) -> str:
        if self.industry == "target" and 50 <= self.company_size <= 500:
            return "tier_1"
        if self.industry == "target" or self.industry == "adjacent":
            return "tier_2"
        return "tier_3"


@dataclass
class RoutingDecision:
    contact_id: int
    score: int
    rule_name: str
    pipeline: str
    owner_type: str
    owner_name: str
    timestamp: str


@dataclass
class RoutingRule:
    name: str
    pipeline: str
    owner_type: str
    priority: int
    match_fn: callable


@dataclass
class Owner:
    name: str
    team: str
    territory: str
    active_leads: int
    capacity: int = 50


# ── Scoring Engine ──────────────────────────────────────────────────────────

def score_icp_fit(ctx: LeadContext) -> int:
    """ICP fit dimension (0-100)."""
    score = 0
    role_map = {"c-level": 100, "vp": 100, "director": 80, "manager": 60, "ic": 40, "wrong": 0}
    score += role_map.get(ctx.role, 0) * 0.35

    if 50 <= ctx.company_size <= 500:
        score += 100 * 0.35
    elif 500 < ctx.company_size <= 2000:
        score += 80 * 0.35
    elif 10 <= ctx.company_size <= 49:
        score += 60 * 0.35
    else:
        score += 30 * 0.35

    industry_map = {"target": 100, "adjacent": 60, "non-target": 0}
    score += industry_map.get(ctx.industry, 0) * 0.30

    return int(score)


def score_intent(ctx: LeadContext) -> int:
    """Intent signal dimension (0-100)."""
    intent_map = {
        "high": 100,        # demo req, pricing, free trial
        "medium": 60,       # feature pages, case studies
        "low": 20,          # blog, homepage
        "none": 0,
    }
    score = intent_map.get(ctx.intent_signal, 0)

    high_intent_pages = ("/demo", "/pricing", "/trial", "/request")
    medium_intent_pages = ("/features", "/case-studies", "/comparison")
    low_intent_pages = ("/blog", "/about", "/careers")

    page = ctx.page_visited.lower()
    if any(p in page for p in high_intent_pages):
        score = max(score, 100)
    elif any(p in page for p in medium_intent_pages):
        score = max(score, 60)
    elif any(p in page for p in low_intent_pages):
        score = max(score, 20)

    return score


def score_engagement(ctx: LeadContext) -> int:
    """Engagement dimension (0-100)."""
    if ctx.email_clicked or ctx.visit_count >= 5:
        return 100
    if ctx.email_opened or ctx.visit_count >= 3:
        return 60
    if ctx.visit_count >= 1:
        return 30
    return 0


def score_enrichment(ctx: LeadContext) -> int:
    """Enrichment bonus dimension (0-100)."""
    score = 30  # baseline (no data)
    if ctx.is_funded and ctx.funding_amount and ctx.funding_amount >= 10_000_000:
        score = max(score, 100)
    elif ctx.is_funded:
        score = max(score, 70)
    if ctx.relevant_tech_stack:
        score = max(score, 60)
    if ctx.hiring_relevant:
        score = max(score, 80)
    return score


def calculate_score(ctx: LeadContext) -> int:
    """Weighted composite score 0-100."""
    weights = {"icp": 0.40, "intent": 0.25, "engagement": 0.20, "enrichment": 0.15}

    icp = score_icp_fit(ctx)
    intent = score_intent(ctx)
    engagement = score_engagement(ctx)
    enrichment = score_enrichment(ctx)

    ctx.score = int(
        icp * weights["icp"]
        + intent * weights["intent"]
        + engagement * weights["engagement"]
        + enrichment * weights["enrichment"]
    )
    return ctx.score


# ── Routing Engine ──────────────────────────────────────────────────────────

def build_rules() -> list[RoutingRule]:
    """Define routing rules in priority order."""

    def _match_enterprise_icp(ctx):
        return ctx.score >= 80 and ctx.company_tier == "tier_1" and ctx.is_buyer_role

    def _match_midmarket_icp(ctx):
        return ctx.score >= 60 and ctx.company_tier in ("tier_1", "tier_2")

    def _match_partner(ctx):
        return ctx.source == "partner"

    def _match_repeat_visitor(ctx):
        return ctx.score >= 60 and ctx.visit_count >= 3

    def _match_low_score(ctx):
        return ctx.score < 40

    def _match_mid_score(ctx):
        return 40 <= ctx.score < 60

    return [
        RoutingRule("Enterprise ICP -> Closer", "closer", "ae", 1, _match_enterprise_icp),
        RoutingRule("Repeat Visitor -> Setter", "setter", "sdr", 2, _match_repeat_visitor),
        RoutingRule("Mid-market ICP -> Setter", "setter", "sdr", 3, _match_midmarket_icp),
        RoutingRule("Partner Sourced -> Partner", "partner", "partner_manager", 4, _match_partner),
        RoutingRule("Mid Score -> Setter", "setter", "sdr", 5, _match_mid_score),
        RoutingRule("Low Score -> Nurture", "nurture", "marketing", 10, _match_low_score),
    ]


OWNERS = [
    Owner("Alice Chen", "ae", "americas", 12),
    Owner("Bob Martinez", "ae", "emea", 8),
    Owner("Carol Smith", "sdr", "americas", 22),
    Owner("David Lee", "sdr", "emea", 14),
    Owner("Eve Johnson", "sdr", "apac", 5),
    Owner("Frank Wilson", "partner_manager", "all", 3),
    Owner("Grace Kim", "marketing", "all", 0),
]


def assign_owner(owner_type: str, territory: str = "") -> Owner:
    """Assign owner by type and territory, respecting capacity."""
    candidates = [o for o in OWNERS if o.team == owner_type]
    if not candidates:
        return Owner("Unassigned", owner_type, "", 0)

    # Try territory match first
    if territory:
        territorial = [o for o in candidates if o.territory == territory and o.active_leads < o.capacity]
        if territorial:
            return territorial[0]

    # Fall back to lowest load
    candidates.sort(key=lambda o: o.active_leads)
    return candidates[0]


def route_lead(ctx: LeadContext) -> RoutingDecision:
    """Apply routing rules and assign owner."""
    calculate_score(ctx)

    rules = build_rules()
    rules.sort(key=lambda r: r.priority)

    for rule in rules:
        if rule.match_fn(ctx):
            ctx.pipeline = rule.pipeline
            ctx.owner_type = rule.owner_type
            ctx.rule_name = rule.name

            owner = assign_owner(rule.owner_type)
            ctx.owner_name = owner.name
            owner.active_leads += 1  # track capacity consumption
            break
    else:
        # Fallback
        ctx.pipeline = "nurture"
        ctx.owner_type = "marketing"
        ctx.rule_name = "Fallthrough -> Nurture"
        ctx.owner_name = "Grace Kim"

    return RoutingDecision(
        contact_id=ctx.contact_id,
        score=ctx.score,
        rule_name=ctx.rule_name,
        pipeline=ctx.pipeline,
        owner_type=ctx.owner_type,
        owner_name=ctx.owner_name,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


# ── Fixtures — 10 Synthetic Leads ───────────────────────────────────────────

LEADS = [
    LeadContext(
        contact_id=1001, name="Sarah Miller", company="TechFlow Inc",
        company_size=180, industry="target", role="vp", title="VP Engineering",
        source="website", intent_signal="high", email_opened=True, email_clicked=True,
        page_visited="/demo", visit_count=5, is_funded=True, funding_amount=25_000_000,
        relevant_tech_stack=True, hiring_relevant=True,
    ),
    LeadContext(
        contact_id=1002, name="James Cooper", company="DataBridge Solutions",
        company_size=45, industry="target", role="manager", title="Marketing Manager",
        source="linkedin_ad", intent_signal="medium", email_opened=True, email_clicked=False,
        page_visited="/features", visit_count=3, is_funded=False, funding_amount=None,
        relevant_tech_stack=False, hiring_relevant=False,
    ),
    LeadContext(
        contact_id=1003, name="Priya Patel", company="CloudScale Ltd",
        company_size=320, industry="target", role="c-level", title="CTO",
        source="referral", intent_signal="high", email_opened=True, email_clicked=True,
        page_visited="/pricing", visit_count=8, is_funded=True, funding_amount=50_000_000,
        relevant_tech_stack=True, hiring_relevant=True,
    ),
    LeadContext(
        contact_id=1004, name="Tom Williams", company="SmallBiz Analytics",
        company_size=8, industry="adjacent", role="ic", title="Data Analyst",
        source="blog", intent_signal="low", email_opened=False, email_clicked=False,
        page_visited="/blog/gtm-guide", visit_count=1, is_funded=False, funding_amount=None,
        relevant_tech_stack=False, hiring_relevant=False,
    ),
    LeadContext(
        contact_id=1005, name="Aisha Mohammed", company="Enterprise Systems Co",
        company_size=1200, industry="target", role="director", title="Director of Sales",
        source="partner", intent_signal="medium", email_opened=True, email_clicked=True,
        page_visited="/case-studies", visit_count=4, is_funded=True, funding_amount=100_000_000,
        relevant_tech_stack=True, hiring_relevant=True,
    ),
    LeadContext(
        contact_id=1006, name="Ryan O'Brien", company="GrowthHackers Inc",
        company_size=22, industry="non-target", role="manager", title="Growth Manager",
        source="google_ad", intent_signal="high", email_opened=True, email_clicked=False,
        page_visited="/trial", visit_count=2, is_funded=False, funding_amount=None,
        relevant_tech_stack=False, hiring_relevant=False,
    ),
    LeadContext(
        contact_id=1007, name="Mei Lin", company="ProductLabs",
        company_size=60, industry="target", role="vp", title="VP Product",
        source="website", intent_signal="medium", email_opened=True, email_clicked=True,
        page_visited="/case-studies", visit_count=6, is_funded=False, funding_amount=None,
        relevant_tech_stack=True, hiring_relevant=True,
    ),
    LeadContext(
        contact_id=1008, name="Carlos Rivera", company="MegaCorp Global",
        company_size=5000, industry="target", role="ic", title="Business Analyst",
        source="linkedin_ad", intent_signal="low", email_opened=False, email_clicked=False,
        page_visited="/about", visit_count=1, is_funded=True, funding_amount=500_000_000,
        relevant_tech_stack=False, hiring_relevant=False,
    ),
    LeadContext(
        contact_id=1009, name="Emma Watson", company="FulfillmentPro",
        company_size=150, industry="target", role="director", title="Director of Ops",
        source="organic", intent_signal="medium", email_opened=True, email_clicked=True,
        page_visited="/features/automation", visit_count=4, is_funded=False, funding_amount=None,
        relevant_tech_stack=True, hiring_relevant=False,
    ),
    LeadContext(
        contact_id=1010, name="Raj Kapoor", company="OldSchool Corp",
        company_size=300, industry="non-target", role="c-level", title="CEO",
        source="organic", intent_signal="none", email_opened=False, email_clicked=False,
        page_visited="/", visit_count=1, is_funded=False, funding_amount=None,
        relevant_tech_stack=False, hiring_relevant=False,
    ),
]


# ── Output Formatters ───────────────────────────────────────────────────────

def print_header(text: str):
    width = 72
    print(f"\n{'=' * width}")
    print(f"  {text}")
    print(f"{'=' * width}")


def print_score_breakdown(ctx: LeadContext):
    icp = score_icp_fit(ctx)
    intent = score_intent(ctx)
    engagement = score_engagement(ctx)
    enrichment = score_enrichment(ctx)

    print(f"    ICP Fit:         {icp:>3}/100  (x0.40)")
    print(f"    Intent Signal:   {intent:>3}/100  (x0.25)")
    print(f"    Engagement:      {engagement:>3}/100  (x0.20)")
    print(f"    Enrichment:      {enrichment:>3}/100  (x0.15)")
    print(f"    ------------------------------")
    print(f"    Composite Score: {ctx.score:>3}/100")


def print_lead_card(ctx: LeadContext, decision: RoutingDecision):
    print(f"\n  +- {ctx.name:25s} | {ctx.company:25s} | {ctx.title:25s}")
    print(f"  | Company: {ctx.company_size} employees, {ctx.industry}  | Role: {ctx.role}")
    print(f"  | Source: {ctx.source:15s} | Intent: {ctx.intent_signal:6s} | Visits: {ctx.visit_count}")
    print_score_breakdown(ctx)
    print(f"  |")
    print(f"  | -> {decision.rule_name}")
    print(f"  | -> Pipeline: {decision.pipeline:10s} | Owner: {decision.owner_name:20s}")
    print(f"  +")


def print_pipeline_summary(decisions: list[RoutingDecision]):
    print_header("Pipeline Summary")

    counts = {}
    for d in decisions:
        counts[d.pipeline] = counts.get(d.pipeline, 0) + 1

    total = len(decisions)
    print(f"\n  {'Pipeline':<15s} {'Leads':>6s} {'%':>7s}")
    print(f"  {'-' * 30}")
    for pipe in ["closer", "setter", "partner", "nurture"]:
        c = counts.get(pipe, 0)
        pct = (c / total) * 100 if total else 0
        icon = {"closer": "$", "setter": "@", "partner": "&", "nurture": "~"}
        print(f"  {icon.get(pipe, ' ')} {pipe:<15s} {c:>6d} {pct:>6.0f}%")
    print(f"  ------------------------------")
    print(f"     {'Total':<15s} {total:>6d} 100%")


def print_owner_load(owners: list[Owner]):
    print_header("Owner Load (After Routing)")
    print(f"\n  {'Name':<20s} {'Team':<18s} {'Leads':>6s}")
    print(f"  {'-' * 46}")
    for o in sorted(owners, key=lambda o: o.active_leads, reverse=True):
        print(f"  {o.name:<20s} {o.team:<18s} {o.active_leads:>6d}")


# ── Main ────────────────────────────────────────────────────────────────────

def main():
    is_demo = "--demo" in sys.argv
    is_dry_run = "--dry-run" in sys.argv

    print_header("HubSpot Revenue Infrastructure - Lead Routing Demo")
    print(f"  Time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"  Leads: {len(LEADS)}  |  Owners: {len(OWNERS)}  |  Rules: {len(build_rules())}")

    if is_dry_run:
        print("\n  [dry-run] Rules loaded, scoring engine ready. Pass --demo to execute.")
        rules = build_rules()
        for r in sorted(rules, key=lambda r: r.priority):
            print(f"  {r.priority:>2}. {r.name:<35s} -> {r.pipeline:<10s} ({r.owner_type})")
        return

    if is_demo:
        print("\n  -- Scoring & Routing Engine --")

    decisions: list[RoutingDecision] = []
    for ctx in LEADS:
        decision = route_lead(ctx)
        decisions.append(decision)
        if is_demo:
            print_lead_card(ctx, decision)
            time.sleep(0.05)  # subtle delay for readability

    print_pipeline_summary(decisions)
    print_owner_load(OWNERS)

    # JSON output for programmatic consumption
    if "--json" in sys.argv:
        output = {
            "timestamp": datetime.utcnow().isoformat(),
            "leads_processed": len(decisions),
            "pipeline_distribution": {
                pipe: sum(1 for d in decisions if d.pipeline == pipe)
                for pipe in set(d.pipeline for d in decisions)
            },
            "decisions": [asdict(d) for d in decisions],
        }
        print(f"\n  JSON output:\n  {json.dumps(output, indent=2)[:2000]}")

    # Routing log entries (what would be written to HubSpot custom object)
    print_header("Routing Log (HubSpot Custom Object Entries)")
    print(f"  {'ID':>5s} {'Rule':<35s} {'Pipeline':<12s} {'Owner':<20s} {'Score':>5s}")
    print(f"  {'-' * 80}")
    for d in decisions:
        print(f"  {d.contact_id:>5d} {d.rule_name:<35s} {d.pipeline:<12s} {d.owner_name:<20s} {d.score:>5d}")

    return decisions


if __name__ == "__main__":
    main()
