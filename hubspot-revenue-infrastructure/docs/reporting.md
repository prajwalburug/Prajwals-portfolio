# Dashboards & Reporting

## Dashboard 1: Pipeline Health (Ops + Leadership)

Mirrors the revenue dashboard from `gtm-intelligence-platform`.

| Component | Type | Purpose |
|-----------|------|---------|
| Pipeline by Stage | Funnel chart | Volume + value in each stage |
| Velocity by Stage | Bar chart | Avg days in each stage, trend line |
| Win Rate by Motion | Bar chart | Inbound vs outbound vs partner win rates |
| Forecast by Category | Number card | Commit / best case / pipeline totals |
| Stale Deals | Table | Deals >14d without activity, with owner |
| Risk Distribution | Pie chart | % of deals by risk band (low/med/high) |
| Pipeline Coverage | Number card | Pipeline / quota ratio by rep |

## Dashboard 2: Team Performance (Sales Manager)

| Component | Type | Purpose |
|-----------|------|---------|
| Rep Leaderboard | Table | Deals created, meetings, won, amount (MTD) |
| Activity by Rep | Bar chart | Calls, emails, meetings logged |
| Conversion by Stage | Funnel | Step-by-step conversion per rep |
| Top Sources by Rep | Stacked bar | Which channels generate their pipeline |
| Setter → Closer Handoff | Number card | % of setter meetings that progress to demo |
| Time to First Action | Bar chart | Avg time from lead assign to first outreach |

## Dashboard 3: Marketing Attribution (Marketing)

| Component | Type | Purpose |
|-----------|------|---------|
| Pipeline by Channel | Bar chart | Pipeline created per channel (first-touch) |
| Revenue by Campaign | Table | Attributed revenue, cost, ROI per campaign |
| Lead Volume by Source | Line chart | Daily/weekly leads by source |
| Conversion by Source | Funnel | Source → MQL → SQL → Opp → Won per source |
| Cost per Pipeline | Number card | Total spend / pipeline created |
| Campaign Comparison | Table | Side-by-side: impressions, clicks, leads, pipeline |

## Dashboard 4: Fulfillment Operations (Delivery)

| Component | Type | Purpose |
|-----------|------|---------|
| Tickets by Status | Number cards | On deck / in progress / done / blocked |
| Active Tickets | Table | Owner, deal, days in progress |
| Blocked Tickets | Table | Days blocked, blocker reason |
| Avg Fulfillment Time | Bar chart | Days from ticket created to done |
| Fulfillment by Rep | Bar chart | Completed count per month |
| Handoff Lag | Number card | Hours from deal won → ticket assigned |

## Dashboard 5: Outbound Engine (SDR Team)

| Component | Type | Purpose |
|-----------|------|---------|
| Signals Detected | Number card | Total signals this week |
| Signals Acted Upon | Number card | % of signals that triggered sequence |
| Sequence Performance | Table | Sequence name, sent, replied, meeting booked |
| Reply Rate by Signal Type | Bar chart | Which signal types convert best |
| Top Accounts | Table | Company, signals, sequence step, status |
| Pipeline from Outbound | Number card | Pipeline created this month from outbound |

## Dashboard 6: Full-Funnel Executive Summary (CEO)

| Component | Type | Purpose |
|-----------|------|---------|
| Revenue Waterfall | Waterfall chart | Leads → MQLs → SQLs → Opps → Won (count + value) |
| Revenue vs Target | Gauge chart | % of quarterly/numberly target achieved |
| New Business vs Expansion | Pie chart | Revenue split |
| Pipeline by Owner | Bar chart | Pipeline value per rep |
| Lead-to-Win Time | Number card | Median days from first touch to close |
| Top 5 Deals | Table | Largest active deals with risk score |

## Report Definitions

### Custom Report: Pipeline Velocity Index

```
Formula:
  Velocity = (Deal Count × Win Rate × Avg Deal Size) / Sales Cycle Days

Measures:
  - Overall funnel efficiency
  - Per-rep efficiency
  - Per-source efficiency
```

### Custom Report: Lead-to-Win Conversion

```
Fields: Contact created date, deal created date, deal closed date, source
Filters: Closed won only, last 12 months
Output: Funnel with drop-off at each stage count
```

### Custom Report: Rep Capacity Check

```
Fields: Owner, active lead count, active deal count, last activity date
Filters: Open deals + unclosed leads
Output: Over-capacity flag (active > 50 = over), stale flag (no activity > 5d)
```

### Custom Report: Attribution Source Quality

```
Fields: Source, pipeline created, revenue created, win rate, avg deal size, avg cycle days
Filter: Deals closed in period
Output: Ranked by pipeline created descending
```

## Scheduled Report Delivery

| Report | Recipients | Frequency | Channel |
|--------|------------|-----------|---------|
| Pipeline Health | Ops + Sales Leadership | Monday AM | Email + Slack |
| Team Performance | Sales Manager | Daily | Slack (automated digest) |
| Marketing Attribution | Marketing | Weekly (Monday) | Email |
| Fulfillment | Delivery Lead | Daily | Slack |
| Outbound Engine | SDR Lead | Weekly (Wednesday) | Email |
| Executive Summary | CEO | Weekly (Monday) | Email + Slack |
| Lead Recycling | SDR Team | Weekly (Friday) | Slack |
| Attribution Source Quality | All | Monthly | Email |
