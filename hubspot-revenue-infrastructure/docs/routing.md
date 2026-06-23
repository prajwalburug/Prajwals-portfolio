# Lead Scoring & Routing

## AI Lead Scorer

The scorer runs on every new inbound contact. It produces a 0-100 score across four weighted dimensions:

| Dimension | Weight | Sources |
|-----------|--------|---------|
| ICP Fit | 40% | Firmographics, industry, company size, role |
| Intent Signal | 25% | Page visited, form submitted, content downloaded |
| Engagement | 20% | Email open/click, chat initiated, time on site |
| Enrichment | 15% | Funding, tech stack, hiring, leadership changes |

### ICP Fit (0-100)

```
Role match:
  C-level / VP       → 100
  Director            → 80
  Manager             → 60
  IC                  → 40
  Wrong role          → 0

Company size match:
  50-500              → 100 (target ICP)
  500-2000            → 80
  10-49               → 60
  <10 or >2000        → 30

Industry match:
  Target industries    → 100
  Adjacent industries  → 60
  Non-target           → 0

→ Weighted average for ICP Fit
```

### Intent Signal (0-100)

```
High intent (demo request, pricing page, free trial signup)     → 100
Medium intent (feature pages, case studies, comparison pages)    → 60
Low intent (blog posts, homepage, careers, about us)             → 20
None                                                             → 0
```

### Engagement (0-100)

```
Email replied, meeting booked            → 100
Email clicked, chat responded            → 60
Email opened, page viewed                → 30
No engagement                            → 0
```

### Enrichment Bonus (0-100)

```
Recently funded ($10M+)                  → 100
Hiring for relevant roles                → 80
Using relevant tech stack                → 60
Switched from competitor                 → 100
No enrichment data available             → 30
```

## Routing Rules

```python

ROUTING_RULES = [
    {
        "name": "Enterprise ICP → Closer",
        "condition": lambda s: s.score >= 80 and s.company_tier == "tier_1" and s.role == "buyer",
        "pipeline": "closer",
        "owner_type": "ae",
        "priority": 1,
    },
    {
        "name": "Mid-market ICP → Setter",
        "condition": lambda s: s.score >= 60 and s.company_tier in ("tier_1", "tier_2"),
        "pipeline": "setter",
        "owner_type": "sdr",
        "priority": 2,
    },
    {
        "name": "Partner sourced → Partner",
        "condition": lambda s: s.source == "partner",
        "pipeline": "partner",
        "owner_type": "partner_manager",
        "priority": 3,
    },
    {
        "name": "Low score → Nurture",
        "condition": lambda s: s.score < 40,
        "pipeline": "nurture",
        "owner_type": "marketing",
        "priority": 10,
    },
    {
        "name": "Mid score → Setter",
        "condition": lambda s: 40 <= s.score < 60,
        "pipeline": "setter",
        "owner_type": "sdr",
        "priority": 5,
    },
    {
        "name": "Repeat visitor → Setter (escalate)",
        "condition": lambda s: s.score >= 60 and s.visit_count >= 3,
        "pipeline": "setter",
        "owner_type": "sdr",
        "priority": 2,
    },
]
```

## Owner Assignment

After routing pipeline is determined, assign a specific owner:

```
1. Territory match? → Assign that AE/SDR
2. Capacity check?  → Under 50 active leads? → Assign
3. Over capacity?   → Round-robin to team
4. No team?         → Queue for manager assignment
```

Rules are evaluated in priority order. First match wins. Every routing decision is logged to the Routing Log custom object with the rule name, score, and timestamp.

## Lead Recycling

Leads that go cold or are disqualified are recycled back through the scorer weekly:

- **Disqualified with future intent:** Re-enter nurture, re-score in 30 days
- **No response after 14 days:** Return to setter queue with freshness penalty (-10 score)
- **Meeting booked but no-show:** Return to setter with urgency flag (same day follow-up)
- **Opp lost but re-engageable:** Flag for setter outreach after 90 days
