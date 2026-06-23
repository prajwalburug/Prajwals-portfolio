# HubSpot Revenue Infrastructure

One module in the [Founder OS](../founder-os/) — an AI-powered operating system for solo GTM founders. This module handles lead scoring, routing, attribution, and deal risk monitoring via the HubSpot API and MCP bridge to AI agents.

## Architecture

```
                    ┌─────────────────────────────┐
                    │    Traffic Sources           │
                    │  Paid · Organic · Outbound   │
                    │  Partner · Referral          │
                    └─────────────┬───────────────┘
                                  │
                    ┌─────────────▼───────────────┐
                    │    Lead Ingestion            │
                    │  HubSpot Forms + n8n Webhook │
                    └─────────────┬───────────────┘
                                  │
                    ┌─────────────▼───────────────┐
                    │    AI Lead Scorer            │
                    │  ICP fit (40%) · Intent      │
                    │  (25%) · Engagement (20%) ·  │
                    │  Enrichment (15%)            │
                    │  → Score 0-100               │
                    └─────────────┬───────────────┘
                                  │
                    ┌─────────────▼───────────────┐
                    │    Routing Engine             │
                    │  6 priority rules → pipeline │
                    │  + owner assignment           │
                    │  + HubSpot custom object log  │
                    └──────┬──────────┬───────────┘
                           │          │
              ┌────────────▼──┐  ┌────▼────────────┐
              │  Closer Pipe  │  │  Setter Pipe    │
              │  (AE, 80+)    │  │  (SDR, 60-79)   │
              └───────────────┘  └─────────────────┘
                           │          │
              ┌────────────▼──────────▼────────────┐
              │    Attribution (Position-Based)     │
              │  First touch 40% · Middle 20%       │
              │  Last touch 40%                     │
              │  → Channel ROI, pipeline sourced   │
              └──────────────────┬─────────────────┘
                                 │
                    ┌────────────▼───────────────┐
                    │    Dashboards & Reports     │
                    │  Pipeline Health · Team     │
                    │  Performance · Attribution  │
                    │  Fulfillment · Outbound     │
                    └────────────────────────────┘
```

## For Solo Founders

This module is designed for a solo founder running their own GTM. It handles the tedious day-to-day tasks that eat your time:

| Your Problem | What This Does |
|-------------|----------------|
| "Is this lead worth my time?" | Auto-scores every inbound (0-100) across 4 dimensions. Hot leads ping you, cold leads go to nurture. |
| "Which deal needs my attention?" | Daily risk scan across all open deals. Flags stale, no-champion, budget-unknown deals with a next-best-action recommendation. |
| "Where did this lead come from?" | Position-based attribution tracks every touchpoint. First-touch + last-touch credited. Campaign ROI calculable. |
| "I closed a deal — now what?" | Auto-creates a fulfillment ticket, attaches all deal context, notifies you. No chasing. |
| "Should I follow up?" | Lead recycling workflow re-scores cold leads weekly. Freshness penalty prevents endless queue. |

## HubSpot API + MCP Integration

This module connects to your GTM ecosystem in two ways:

### HubSpot REST API
The n8n workflows use HubSpot's REST API for CRUD operations:
- **Contacts API** — create, update, search contacts with custom properties
- **Deals API** — create deals, update stages, write risk scores
- **Tickets API** — create fulfillment tickets post-close
- **Webhooks** — real-time triggers on contact/deal creation
- **Custom Objects API** — Routing Log, Signal Event, Attribution Touch objects

### MCP Bridge (Connects to GTM Intelligence Platform)
The MCP server at `../gtm-intelligence-platform/code/mcp_server.py` adds AI-agent capabilities:

```
Founder OS ──► Task Orchestrator ──► HubSpot Module
                                       │
                              ┌────────▼────────┐
                              │  MCP Tools:      │
                              │  • score_opp()   │
                              │  • search_deals()│
                              │  • enrich_acc()  │
                              │  • get_transc()  │
                              └─────────────────┘
```

The `score_opp` MCP tool writes only `_c` suffixed custom fields to HubSpot deals (governed writes — never touches canonical CRM fields).

## Pipeline Design

| Pipeline | Object | Owner | Stages |
|----------|--------|-------|--------|
| Setter | Contact + Deal | SDR | New → Assigned → In Progress → Meeting Booked → Meeting Done → Disqualified/Recycled |
| Closer | Deal | AE | Discovery → Qualified → Demo Done → Proposal → Negotiation → Closed Won/Lost |
| Fulfillment | Ticket | Delivery | On Deck → In Progress → Review → Done → Blocked |
| Partner | Deal | Partner Manager | Introduced → Engaged → Partner Opp → Closed Won/Lost |

## Custom Properties

Key custom properties on standard HubSpot objects:

| Object | Property | Type | Purpose |
|--------|----------|------|---------|
| Contact | `inbound_lead_score` | Number | AI score 0-100 |
| Contact | `routing_status` | Dropdown | unassigned/assigned/accepted/recycled |
| Contact | `routing_owner_type` | Dropdown | setter/closer/nurture |
| Deal | `meddic_score` | Number | Composite MEDDIC 0-10 |
| Deal | `deal_risk_score` | Number | Risk score 0-100 |
| Deal | `deal_risk_flags` | Multi-checkbox | stalled/no_champion/competition/budget_unknown |
| Deal | `deal_next_action` | Text | AI-recommended next action |
| Deal | `attribution_source_1` | Text | Top attribution source |
| Deal | `fulfillment_ticket_id` | Number | Linked fulfillment ticket |
| Company | `company_icp_score` | Number | ICP fit score |

## Scoring Engine

```
Composite Score = ICP Fit × 0.40 + Intent Signal × 0.25 
                 + Engagement × 0.20 + Enrichment × 0.15
```

### Routing Rules (priority order)

1. **Score ≥ 80 + Tier 1 + Buyer** → Closer pipeline (AE)
2. **Score ≥ 60 + Visit ≥ 3** → Setter pipeline (SDR)
3. **Score ≥ 60 + Tier 1/2** → Setter pipeline (SDR)
4. **Partner source** → Partner pipeline (Partner Manager)
5. **Score 40-59** → Setter pipeline (SDR)
6. **Score < 40** → Nurture (Marketing)

## Founder Time Savings

| Task | Manual (Before) | Automated (After) | Hours/Wk |
|------|----------------|-------------------|----------|
| Lead triage | Check inbox, manually sort, decide who to call | Auto-scored + routed to right pipeline. You only touch hot leads. | 3-4 |
| Deal health | Manual pipeline scrub, export to spreadsheet, squint at stale dates | Daily cron scores every deal, flags risk, recommends next action | 2-3 |
| Reporting | Export CRM data, build pivot tables | Live dashboards: pipeline health, attribution, team perf, fulfillment | 2-3 |
| Fulfillment handoff | Slack the delivery person, chase scope, re-explain context | Auto ticket created with full deal context on Close Won | 2 |
| Outbound signals | Scan LinkedIn, TechCrunch, manually research | Signal detection → enrichment → route directly | 2-3 |
| **Total recovered** | | | **11-15 hrs/wk** |

The system pays for itself in time saved within the first week.

## Skills Inventory

Every Opencode skill that contributed to this project, with source:

| Skill | Source | Type | What It Does Here |
|-------|--------|------|-------------------|
| [`brainstorming`](https://github.com/obra/superpowers) | Superpowers (built-in) | Process | Designed lead routing rules, scoring weight dimensions, pipeline stages |
| [`writing-plans`](https://github.com/obra/superpowers) | Superpowers (built-in) | Process | Structured project into docs/ architecture before writing code |
| [`verification-before-completion`](https://github.com/obra/superpowers) | Superpowers (built-in) | Process | Validated mock.py runs, tested routing logic with 10 scenarios |
| [`using-superpowers`](https://github.com/obra/superpowers) | Superpowers (built-in) | Process | Loaded skill pipeline before every design decision |
| [`writing-skills`](https://github.com/obra/superpowers) | Superpowers (built-in) | Authoring | Created portable SKILL.md for reuse |
| [`dispatching-parallel-agents`](https://github.com/obra/superpowers) | Superpowers (built-in) | Process | Created docs + code files in parallel batches |
| [`customize-opencode`](https://github.com/obra/superpowers) | Superpowers (built-in) | Config | Configured OpenCode agent behavior for context engineering |
| [`pipeline-reviewer`](.agents/skills/gtm-pipeline-reviewer/) | `.agents/skills/` | Domain | Informed deal risk scoring logic and pipeline health checks |
| [`lead-enrichment`](.agents/skills/gtm-lead-enrichment/) | `.agents/skills/` | Domain | Scoring enrichment dimension design |
| [`campaign-builder`](.agents/skills/gtm-campaign-builder/) | `.agents/skills/` | Domain | Pipeline stage design across GTM motions |
| [`personalization-writer`](.agents/skills/gtm-personalization-writer/) | `.agents/skills/` | Domain | Email structure for outbound routing touchpoints |
| [`signal-monitor`](.agents/skills/gtm-signal-monitor/) | `.agents/skills/` | Domain | Signal-based outbound workflow design |
| [`reply-classifier`](.agents/skills/gtm-reply-classifier/) | `.agents/skills/` | Domain | Lead recycling workflow logic |

## Installation Guide

### Prerequisites

| Tool | Version | Why |
|------|---------|-----|
| Python | 3.11+ | All scoring engines and CLI tools |
| n8n | 1.x (self-hosted or cloud) | Workflow automation between HubSpot and code |
| HubSpot | Free tier+ | CRM, custom objects, workflows, dashboards |

### Step 1: Run the Demo (5 minutes)

```bash
# Clone the portfolio repo
git clone git@github.com:prajwalburug/Prajwals-portfolio.git
cd Prajwals-portfolio/hubspot-revenue-infrastructure

# Run the scoring + routing engine (no credentials needed)
python code/hubspot_mock.py --demo
```

You'll see 10 synthetic leads scored and routed with full breakdowns.

### Step 2: Dry-Run the Rules

```bash
python code/hubspot_mock.py --dry-run
```

Shows all 6 routing rules with priority and target pipeline. No execution.

### Step 3: Import n8n Workflows (30 minutes)

1. Open your n8n instance
2. Import each JSON from `n8n/`:
   - `lead-lifecycle.json` — Lead ingestion → scoring → routing
   - `deal-intel.json` — Daily deal risk scoring + NBA generation
   - `fulfillment-handoff.json` — Sales → fulfillment ticket on Close Won
3. Configure HubSpot credentials in n8n:
   - HubSpot OAuth or Private App token
   - Required scopes: `crm.objects.contacts.write`, `crm.objects.deals.write`, `crm.objects.tickets.write`
4. Configure Slack webhooks for alerts (optional)
5. Set up Clearbit/HubSpot enrichment API key for the enrich step

### Step 4: Configure HubSpot Properties (45 minutes)

Create custom properties as defined in `docs/objects.md`:
- Contact properties: `inbound_lead_score`, `routing_status`, `routing_owner_type`, etc.
- Deal properties: `deal_risk_score`, `deal_risk_flags`, `deal_next_action`, `attribution_source_1`, etc.
- Company properties: `company_icp_score`, `company_tier`
- Custom objects: Routing Log, Signal Event, Attribution Touch

### Step 5: Set Up Workflows (30 minutes)

1. Create HubSpot workflows for:
   - **Lead Recycling** — weekly: re-score cold leads, freshness penalty
   - **Nurture Sequences** — enroll low-scoring leads, re-score after sequence
   - **Attribution Processing** — on deal reached Proposal stage, run attribution model
2. Set up Slack alert channels (optional):
   - `#leads-hot` — new high-score leads
   - `#deal-risk` — deals with risk > 60
   - `#sales-wins` — closed won deals
   - `#fulfillment` — new fulfillment tickets

### Step 6: Connect to Founder OS (15 minutes)

```bash
# Back in the portfolio root
cd ../founder-os

# Run the orchestrator (routes tasks to this module automatically)
python code/demo.py --demo --message "score a lead from inbound"
```

The Founder OS task orchestrator classifies tasks and routes them to the HubSpot module automatically.

### Step 7: MCP Integration (optional, 15 minutes)

If you use the GTM Intelligence Platform's MCP server:

```json
// Add to your MCP client config
{
  "mcpServers": {
    "hubspot-revenue": {
      "command": "python",
      "args": ["../gtm-intelligence-platform/code/mcp_server.py"],
      "env": {
        "HUBSPOT_ACCESS_TOKEN": "your-token-here"
      }
    }
  }
}
```

Now you can query deals, score opportunities, and check pipeline health from any MCP client.

## Zero-Cost Philosophy

Like the [Founder OS](../founder-os/) it belongs to, this module runs entirely on free-tier and open-source tools. The scoring engine is pure Python (no LLM API costs). The n8n workflows run on the free tier. HubSpot's free CRM handles up to 1M contacts.

The only cost is your time designing the architecture. And that's where the 11-15 hrs/wk comes back.

## Project Structure

```
hubspot-revenue-infrastructure/
├── README.md                   # This file
├── docs/
│   ├── architecture.md         # System design overview
│   ├── objects.md              # Custom objects, properties, associations
│   ├── pipelines.md            # Deal pipeline stages across motions
│   ├── routing.md              # Lead scoring and assignment rules
│   ├── attribution.md          # Multi-touch attribution model
│   └── reporting.md            # Dashboard and report specs
├── n8n/
│   ├── lead-lifecycle.json     # Lead ingestion → scoring → routing
│   ├── deal-intel.json         # Deal health scoring + NBA generation
│   └── fulfillment-handoff.json # Sales → fulfillment handoff
└── code/
    └── hubspot_mock.py         # Self-contained demo of routing logic
```

## Quick Start

```bash
python code/hubspot_mock.py --demo
```
