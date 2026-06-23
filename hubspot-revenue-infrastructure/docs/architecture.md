# Architecture: Marketing + Sales OS

## Design Principles

1. **HubSpot is source of truth** — all data converges here. No secondary systems that only ops can query.
2. **Attribution is built in, not bolted on** — every touchpoint is trackable from day one, not retrofitted after the first campaign.
3. **Routing is deterministic, not tribal** — who gets what lead is decided by rules, not whoever happens to be online.
4. **Each team sees only their slice** — setters see leads to work, closers see deals, fulfillment sees booked work. No one drowns in everyone else's noise.
5. **Automations replace notifications** — instead of "a deal changed" Slack messages, the system scores, assigns, alerts, and logs.

## System Context

```
                   ┌─────────────────────────────────────────┐
                   │           HubSpot (Source of Truth)       │
                   │  Contacts · Companies · Deals · Tickets  │
                   │  Custom Objects · Custom Properties      │
                   │  Workflows · Lists · Dashboards          │
                   └──────────┬────────────────────┬──────────┘
                              │                    │
                    ┌─────────▼──────┐    ┌────────▼─────────┐
                    │   n8n Layer   │    │  Built-in Tools    │
                    │  AI Scoring   │    │  Sequences · Forms  │
                    │  Webhook I/O  │    │  Email · Chat · BM  │
                    │  Multi-app    │    │                    │
                    └─────────┬──────┘    └──────────────────┘
                              │
                    ┌─────────▼──────────────────────┐
                    │  External Systems               │
                    │  Paid Ads (Meta, LinkedIn, Google)│
                    │  Outbound (Smartlead, Clay)     │
                    │  Enrichment (Clearbit, ZoomInfo)│
                    │  Fulfillment (project mgmt)     │
                    └────────────────────────────────┘
```

## Data Flow

### Inbound Lead

```
Traffic Source ──► Web Form / Chat ──► HubSpot Contact Created
                                          │
                                    ┌─────▼──────┐
                                    │ n8n Webhook │
                                    └─────┬──────┘
                                          │
                                    ┌─────▼──────────────┐
                                    │ AI Lead Scorer     │
                                    │ ICP fit (1-100)    │
                                    │ Intent signal      │
                                    │ Enrichment lookup  │
                                    └─────┬──────────────┘
                                          │
                          ┌───────────────┼───────────────┐
                          │               │               │
                    ┌─────▼────┐   ┌──────▼──────┐  ┌────▼─────┐
                    │ Setter   │   │ Sales Rep   │  │ Fulfill  │
                    │ Pipeline │   │ Pipeline    │  │ Queue    │
                    │ (SDR)    │   │ (AE)        │  │          │
                    └──────────┘   └─────────────┘  └──────────┘
```

### Outbound Lead

```
Signal (tech adoption, hiring, funding) ──► n8n signal monitor
                                               │
                                         ┌─────▼──────┐
                                         │ Enrich via  │
                                         │ Clay/API    │
                                         └─────┬──────┘
                                               │
                                         ┌─────▼──────┐
                                         │ Create in   │
                                         │ HubSpot     │
                                         └─────┬──────┘
                                               │
                                         ┌─────▼──────┐
                                         │ Route to    │
                                         │ sequence/   │
                                         │ setter      │
                                         └────────────┘
```

### Deal Progression → Fulfillment

```
Deal Won ──► HubSpot Deal Closed Won
                │
          ┌─────▼──────┐
          │ n8n: Create│
          │ Fulfillment│
          │ Ticket     │
          └─────┬──────┘
                │
          ┌─────▼──────┐
          │ Attach deal │
          │ context:    │
          │ scope,      │
          │ contacts,   │
          │ agreements  │
          └─────┬──────┘
                │
          ┌─────▼──────┐
          │ Route to   │
          │ fulfillment│
          │ team queue │
          └────────────┘
```

## Object Model

| Standard Object | Purpose |
|----------------|---------|
| Contact | Individual person — lead, prospect, customer |
| Company | Account — one-to-many contacts |
| Deal | Sales opportunity — has stage, amount, close date |
| Ticket | Fulfillment work item — created post-close |
| Product | Services/products sold — line items on deals |
| Campaign | Marketing initiative — source of attribution |

| Custom Object | Purpose |
|---------------|---------|
| Routing Log | Tracks every lead assignment decision (who, why, when) |
| Signal Event | Outbound signal record — tech adoption, hiring, funding |
| Attribution Touch | Individual touchpoint for multi-touch credit |

## Property Naming Convention

All custom properties follow: `<motion>_<entity>_<field>`

- `inbound_lead_score` — AI lead score for inbound
- `outbound_sequence_step` — Current outbound sequence position
- `partner_commission_pct` — Partner commission rate
- `attribution_source_1` — Primary source for multi-touch
- `fulfillment_ticket_link` — Link to fulfillment ticket
- `routing_reason` — Why this lead was assigned to this owner

## Security & Access

- **Setters:** See contacts, companies, deals in setter pipeline
- **Closers:** See deals in closer pipeline, contacts at deal stage+
- **Fulfillment:** See tickets, associated deal info, contacts
- **Marketers:** See campaigns, attribution data, funnel reports
- **Ops:** Full access — single source of truth enforced here
- **Partners:** View-only deal access via partner portal
