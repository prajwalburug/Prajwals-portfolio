import csv
import json
import os
import random
import argparse
from dataclasses import dataclass, field, asdict


@dataclass
class Prospect:
    name: str
    role: str
    company: str
    industry: str
    linkedin: dict = field(default_factory=dict)
    website: dict = field(default_factory=dict)
    tech_stack: list = field(default_factory=list)
    recent_signal: str = ""
    email: str = ""
    email_source: str = ""
    personalization_lines: list = field(default_factory=list)


PROSPECTS_RAW = [
    {"name": "Sarah Chen", "role": "CEO", "company": "FinTechCo", "industry": "FinTech"},
    {"name": "Marcus Johnson", "role": "VP Sales", "company": "HRTechInc", "industry": "HRTech"},
    {"name": "Emily Rodriguez", "role": "Head of Growth", "company": "MartechPro", "industry": "MarTech"},
    {"name": "David Kim", "role": "CRO", "company": "DevOpsStack", "industry": "DevOps"},
    {"name": "Priya Patel", "role": "CEO", "company": "CyberSecure", "industry": "Cybersecurity"},
    {"name": "Alex Thompson", "role": "Head of Revenue", "company": "DataFlowAI", "industry": "AI/ML"},
    {"name": "Jordan Lee", "role": "VP Marketing", "company": "ContentScale", "industry": "ContentTech"},
    {"name": "Nina Vasquez", "role": "CEO", "company": "PayFlow", "industry": "Payments"},
    {"name": "Ryan O'Brien", "role": "CRO", "company": "SalesPlatform", "industry": "SalesTech"},
    {"name": "Anika Sharma", "role": "Head of Growth", "company": "UserLabs", "industry": "Product Analytics"},
]

LINKEDIN_MOCK = {
    "FinTechCo": {"title": "CEO @ FinTechCo", "tenure": "8 years", "previous": "CRO @ PayFlow", "summary": "GTM-focused CEO, built sales org 0 to 50"},
    "HRTechInc": {"title": "VP Sales @ HRTechInc", "tenure": "12 years", "previous": "Regional Director @ Salesforce", "summary": "Enterprise sales leader, built $10M pipeline"},
    "MartechPro": {"title": "Head of Growth @ MartechPro", "tenure": "5 years", "previous": "Growth Lead @ Amplitude", "summary": "PLG specialist, scaled ARR 3x"},
    "DevOpsStack": {"title": "CRO @ DevOpsStack", "tenure": "3 years", "previous": "Founded CloudMetrics (acquired)", "summary": "3x founder, PLG advocate"},
    "CyberSecure": {"title": "CEO @ CyberSecure", "tenure": "15 years", "previous": "Director @ Fortinet", "summary": "Cybersecurity veteran, first-time founder"},
    "DataFlowAI": {"title": "Head of Revenue @ DataFlowAI", "tenure": "4 years", "previous": "Sales Director @ Databricks", "summary": "AI infrastructure specialist"},
    "ContentScale": {"title": "VP Marketing @ ContentScale", "tenure": "6 years", "previous": "Marketing Director @ HubSpot", "summary": "Content-led growth expert"},
    "PayFlow": {"title": "CEO @ PayFlow", "tenure": "10 years", "previous": "GM @ Stripe", "summary": "Payments veteran, built $100M+ orgs"},
    "SalesPlatform": {"title": "CRO @ SalesPlatform", "tenure": "7 years", "previous": "VP Sales @ Outreach", "summary": "Sales engagement platform expert"},
    "UserLabs": {"title": "Head of Growth @ UserLabs", "tenure": "3 years", "previous": "Growth @ Mixpanel", "summary": "Product analytics growth pro"},
}

WEBSITE_MOCK = {
    "FinTechCo": "Payment processing for SMBs, Stripe/AWS/Segment, 50 employees, Series A $8M",
    "HRTechInc": "HR compliance platform, HubSpot/Gong/SalesLoft, 120 employees, Series B $15M",
    "MartechPro": "Marketing automation for mid-market, Amplitude/Braze/6sense, 80 employees, Series B $12M",
    "DevOpsStack": "DevOps monitoring tool, GitHub/Datadog/PagerDuty, 30 employees, Seed $3M",
    "CyberSecure": "Zero-trust security platform, Cloudflare/Okta/Wiz, 25 employees, Seed $4M",
    "DataFlowAI": "Data pipeline orchestration, Snowflake/Airflow/dbt, 60 employees, Series A $10M",
    "ContentScale": "AI content platform, WordPress/Webflow/SEMrush, 40 employees, Seed $5M",
    "PayFlow": "Cross-border payments, Stripe/Plaid/AWS, 200 employees, Series C $50M",
    "SalesPlatform": "Sales engagement platform, Salesforce/ZoomInfo/Chorus, 150 employees, Series B $20M",
    "UserLabs": "User research platform, Mixpanel/Hotjar/Figma, 35 employees, Seed $2.5M",
}

SIGNALS_MOCK = [
    "Hiring 3 GTM roles",
    "Spoke at SaaStr 2024",
    "Series B announced ($15M)",
    "Blogged about PLG",
    "Hiring first AE",
    "Posted about churn challenges on LinkedIn",
    "Running pilot with Gong",
    "Won Industry Award 2024",
    "Launched new product line",
    "Hiring VP Sales",
]

TECH_STACKS_MOCK = {
    "FinTechCo": ["Stripe", "AWS", "Segment", "HubSpot"],
    "HRTechInc": ["HubSpot", "Gong", "SalesLoft", "ZoomInfo"],
    "MartechPro": ["Amplitude", "Braze", "6sense", "Salesforce"],
    "DevOpsStack": ["GitHub", "Datadog", "PagerDuty", "Slack"],
    "CyberSecure": ["Cloudflare", "Okta", "Wiz", "AWS"],
    "DataFlowAI": ["Snowflake", "Airflow", "dbt", "Fivetran"],
    "ContentScale": ["WordPress", "Webflow", "SEMrush", "Ahrefs"],
    "PayFlow": ["Stripe", "Plaid", "AWS", "Salesforce"],
    "SalesPlatform": ["Salesforce", "ZoomInfo", "Chorus", "Outreach"],
    "UserLabs": ["Mixpanel", "Hotjar", "Figma", "Notion"],
}

EMAIL_SOURCES = ["Hunter.io (domain pattern)", "Apollo (LinkedIn verified)", "Claygent (AI research)", "Not found"]


def generate_email(domain: str) -> tuple:
    pattern = random.choice([
        f"first.last@{domain}",
        f"first@{domain}",
        f"f.last@{domain}",
    ])
    source = random.choice(EMAIL_SOURCES)
    if source == "Not found":
        return ("", source)
    return (pattern, source)


def generate_personalization(prospect: Prospect) -> list:
    first_name = prospect.name.split()[0]
    lines = []

    if prospect.recent_signal and "Hiring" in prospect.recent_signal:
        lines.append(
            f"{first_name}, {prospect.industry} teams scaling like yours are all "
            f"hitting the same hiring bottleneck -- is that where your focus is right now?"
        )
    if prospect.recent_signal and "Spoke" in prospect.recent_signal:
        event = prospect.recent_signal.split("at")[-1].strip()
        lines.append(
            f"Your talk at {event} resonated -- especially the point about "
            f"{prospect.industry} buying behavior shifting."
        )
    if prospect.recent_signal and "Posted" in prospect.recent_signal:
        lines.append(
            f"Saw your post on churn -- most {prospect.industry} founders I talk to "
            f"say the same thing. We've been working on a framework around it."
        )
    stack = TECH_STACKS_MOCK.get(prospect.company, [])
    if any(t in stack for t in ["HubSpot", "Salesforce", "Gong"]):
        lines.append(
            f"Noticed {prospect.company} runs {stack[0]} and {stack[1]} -- we typically "
            f"work with {prospect.industry} teams using that stack who struggle with "
            f"enrichment-to-outbound handoff."
        )
    if not lines:
        lines.append(
            f"{prospect.role}s in {prospect.industry} -- especially at the "
            f"{prospect.company} stage -- tend to focus on building repeatable pipeline. "
            f"Curious what your top channel looks like right now."
        )
    return lines


def build_prospects():
    prospects = []
    for p in PROSPECTS_RAW:
        company = p["company"]
        domain = company.lower().replace(" ", "") + ".com"
        linkedin = LINKEDIN_MOCK.get(company, {})
        website = WEBSITE_MOCK.get(company, "")
        tech_stack = TECH_STACKS_MOCK.get(company, [])
        signal = random.choice(SIGNALS_MOCK)
        email, source = generate_email(domain)

        prospect = Prospect(
            name=p["name"],
            role=p["role"],
            company=company,
            industry=p["industry"],
            linkedin=linkedin,
            website={"summary": website},
            tech_stack=tech_stack,
            recent_signal=signal,
            email=email,
            email_source=source,
        )
        prospect.personalization_lines = generate_personalization(prospect)
        prospects.append(prospect)
    return prospects


def print_enrichment_table(prospects):
    header = (
        f"{'Prospect':<20} {'LinkedIn':<28} {'Website Context':<35} "
        f"{'Tech Stack':<35} {'Signal':<30} {'Email':<25} {'Source':<25}"
    )
    sep = "-" * 198
    print("\n=== Enrichment Table (Clay-Style) ===")
    print(header)
    print(sep)
    for p in prospects:
        li = p.linkedin.get("title", "")[:28]
        ws = p.website.get("summary", "")[:35]
        ts = ", ".join(p.tech_stack[:3])[:35]
        label = f"{p.name} ({p.role} @ {p.company})"
        print(
            f"{label:<20} {li:<28} {ws:<35} {ts:<35} "
            f"{p.recent_signal:<30} {p.email or '<not found>':<25} {p.email_source:<25}"
        )


def print_personalization(prospects):
    print("\n=== Generated Personalization Lines ===")
    for p in prospects:
        print(f"\n  {p.name} | {p.role} @ {p.company} ({p.industry})")
        for line in p.personalization_lines:
            print(f"    -> {line}")
    print()


def export_csv(prospects, path="output/campaign_export.csv"):
    os.makedirs("output", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Name", "Role", "Company", "Industry", "Email", "Source",
            "Personalization_Line_1", "Personalization_Line_2", "Personalization_Line_3"
        ])
        for p in prospects:
            lines = p.personalization_lines + [""] * (3 - len(p.personalization_lines))
            writer.writerow([
                p.name, p.role, p.company, p.industry,
                p.email, p.email_source, *lines
            ])
    print(f"Exported {len(prospects)} prospects to {path}")


def export_json(prospects, path="output/campaign_data.json"):
    os.makedirs("output", exist_ok=True)
    data = [asdict(p) for p in prospects]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Exported {len(prospects)} prospects to {path}")


def main():
    parser = argparse.ArgumentParser(description="AI Personalization Workflow Demo")
    parser.add_argument(
        "--demo", action="store_true", default=True,
        help="Run with 10 synthetic prospects (default)"
    )
    parser.add_argument(
        "--dry-run", action="store_true", default=True,
        help="Show output without side effects (default)"
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Export to JSON instead of console table"
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  AI Personalization Workflow -- Demo Mode")
    print("=" * 60)
    print("  Synthetic prospects: 10")
    print("  Enrichment sources: Hunter.io, Apollo, Claygent")
    print("  Personalization: Template-based (no API keys)")
    print("=" * 60)

    prospects = build_prospects()
    print_enrichment_table(prospects)
    print_personalization(prospects)

    export_csv(prospects)
    if args.json:
        export_json(prospects)

    print("\n=== Summary ===")
    print(f"Total prospects: {len(prospects)}")
    found = sum(1 for p in prospects if p.email)
    print(f"Emails found: {found}/{len(prospects)} ({found/len(prospects)*100:.0f}%)")
    avg = sum(len(p.personalization_lines) for p in prospects)
    print(f"Avg personalization lines: {avg / len(prospects):.1f} per prospect")


if __name__ == "__main__":
    main()
