# Pipeline Design

## Lead Pipeline (Setter)

Each lead is a Contact + optional Deal. Setters work this pipeline to qualify and book meetings.

| Stage | Criteria | Action | Exit |
|-------|----------|--------|------|
| **New** | Raw lead, no contact yet | Auto-score + enrich | Score >= threshold → assign |
| **Assigned** | Has owner, score logged | Setter calls/emails within 1hr | Meeting booked → qualified |
| **In Progress** | Setter working | Sequence active | Met/disqualified |
| **Meeting Booked** | Meeting on calendar | Hand off to closer | Meeting occurs |
| **Meeting Done** | Meeting happened | Setter logs notes, scores closer handoff | Qualified → closer pipeline |
| **Disqualified** | Bad fit, no follow-up | Log reason, tag for nurture if borderline | Archive |
| **Recycled** | Not ready, keep warm | Move to nurture sequence | Nurture completes → re-enter |

## Sales Pipeline (Closer)

Deals are the primary object. One deal per opportunity. Closers own this pipeline.

| Stage | Criteria | Automation | Exit |
|-------|----------|------------|------|
| **Discovery** | Meeting booked, initial call done | Risk score calc, MEDDIC extraction starts | Next call booked |
| **Qualified** | ICP confirmed, budget exists | MEDDIC scored, deal intelligence generated | Demo/pitch set |
| **Demo Done** | Product demo shown | Follow-up sequence started, objection tracking | Proposal sent |
| **Proposal** | Proposal delivered | Risk score refreshed, flags checked | Verbal commit |
| **Negotiation** | Terms being discussed | Deal desk rules checked, margin calc | Signed |
| **Closed Won** | Signed + payment | → Fulfillment ticket created, attribution final | Active customer |
| **Closed Lost** | Lost to competitor/no decision | Log loss reason, recycle if re-engageable | Archive |
| **Stalled** | No activity >14 days | Alert owner, auto-esc, recycle to setter | Activity resumes / lost |

## Partner Pipeline

Partner-sourced deals follow a separate pipeline limited to partners.

| Stage | Criteria | Action |
|-------|----------|--------|
| **Partner Introduced** | Partner sends intro | Enrich + score, partner portal notified |
| **Engaged** | Prospect met | Partner co-sell logged |
| **Partner Opp** | Opportunity created | Commission recorded |
| **Closed Won** | Deal won | Partner payout trigger |
| **Closed Lost** | Lost | Feedback to partner |

## Fulfillment Pipeline (Ticket)

When a deal closes, a Ticket is created in the fulfillment pipeline.

| Stage | Criteria | Action |
|-------|----------|--------|
| **On Deck** | Won deal, ticket created | Queue for assignment |
| **In Progress** | Work started | Time tracking, milestone updates |
| **Review** | Work complete, pending client sign-off | Client notified |
| **Done** | Signed off | Invoice trigger |
| **Blocked** | Waiting on client / external | Auto-notify if blocked >3 days |

## Pipeline Routing Matrix

| Lead Score | Company Tier | Role | Pipeline | Owner Type |
|------------|-------------|------|----------|------------|
| 80-100 | Tier 1 | DM/Buyer | Closer | AE |
| 60-79 | Tier 1 | Influencer | Setter | SDR |
| 40-59 | Tier 2 | Any | Setter | SDR (lower priority) |
| 60-100 | Tier 1-2 | DM/Buyer | Closer | AE (partner sourced) |
| Any | Tier 3 | Any | Nurture | Marketing |
| 0-39 | Any | Any | Nurture | Marketing |
| Partner flag | Any | Any | Partner | Partner Manager |

## Outbound Sequence Flow

```
Signal detected (tech adoption, hiring, etc.)
         │
    ┌────▼────┐
    │ Enrich  │
    │ Company │
    └────┬────┘
         │
    ┌────▼──────────────┐
    │ ICP fit >= 60?    │──No──► Archive signal, no action
    └────┬──────────────┘
         │ Yes
         │
    ┌────▼──────────────┐
    │ Create Contact +   │
    │ Company in HubSpot  │
    │ (if not exists)    │
    └────┬──────────────┘
         │
    ┌────▼──────────────┐
    │ Route to setter    │
    │ pipeline           │
    │ "New" stage        │
    └────┬──────────────┘
         │
    ┌────▼──────────────┐
    │ Enroll in         │
    │ outbound sequence  │
    └───────────────────┘
```

## Capacity-Based Routing

When owners have max capacity, routing escalates:

1. Primary owner (by region/vertical split)
2. Secondary owner (same team, lowest active deal count)
3. Round-robin across team
4. Unassigned queue (manager alerted)
