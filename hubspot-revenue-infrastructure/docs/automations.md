# Automation Workflows

## Workflow 1: Lead Ingestion & Routing

**Trigger:** Contact created (inbound form)

```
1. Contact Created
2. Enrich: Look up company, role, intent signal (via n8n + enrichment API)
3. Score: Run AI lead scorer (ICP fit + engagement + intent + enrichment)
4. Route:
   a. Evaluate routing rules in priority order
   b. First match wins
   c. Assign owner by territory → capacity → round-robin
5. Log: Create Routing Log entry with rule name, score, owner
6. Action:
   - Setter pipeline → Add to "New" stage, send Slack alert
   - Closer pipeline → Add to "Discovery" stage, notify closer
   - Partner pipeline → Tag as partner, notify partner manager
   - Nurture → Enroll in nurture workflow, no alert
7. Update: Set routing_status = "assigned", set owner, set stage
```

## Workflow 2: Deal Intelligence & Risk

**Trigger:** Deal stage changes, or daily cron

```
1. Fetch all open deals (updated in last 24h)
2. For each deal:
   a. Calculate MEDDIC score (0-10) from deal properties
   b. Calculate risk score:
      - Stale >14d → +30
      - No champion → +20
      - Competition detected → +15
      - Budget unknown → +15
      - No next action → +20
   c. Generate next best action:
      - High risk + stalled → "Send executive summary to champion"
      - No champion → "Identify and connect with champion"
      - Competition → "Prepare competitive battlecard"
   d. Update deal properties (score, flags, next action)
3. Alert: High-risk deals (risk >60) → Slack to owner + manager
```

## Workflow 3: Outbound Signal Processing

**Trigger:** Signal detected (scheduled crawl or webhook)

```
1. Signal received (type, company, description, confidence)
2. Check if company exists in HubSpot:
   a. Yes → Update company's signal properties
   b. No → Create company + signal event
3. ICP check:
   a. Match against ICP criteria (industry, size, role)
   b. Score < 60 → Log signal, no action
4. Build contact:
   a. Find decision maker (enrichment API / LinkedIn)
   b. Create contact + associate with company
5. Route to outbound sequence:
   a. Assign to SDR territory
   b. Enroll in appropriate sequence based on signal type
6. Log: Create Signal Event record
```

## Workflow 4: Fulfillment Handoff

**Trigger:** Deal moved to Closed Won

```
1. Deal Closed Won detected
2. Create Ticket in fulfillment pipeline:
   - Title: "Fulfillment: {deal_name}"
   - Linked to: Deal, Company, Primary Contact
   - Description: Copy deal description + scope notes
   - Priority: Based on deal amount (higher = higher priority)
3. Assign to fulfillment team:
   - Round-robin across available fulfillment members
   - Or specific member if deal notes specify
4. Update deal: Set fulfillment_ticket_id
5. Notify:
   - Owner: "Deal won, fulfillment ticket created"
   - Closer: "Passed to fulfillment, ticket #{id}"
   - Fulfillment: "New ticket assigned: {deal_name}"
6. Log: Deal closed won timestamp, fulfillment handoff time
```

## Workflow 5: Lead Recycling

**Trigger:** Weekly scheduled workflow

```
1. Query contacts where:
   - routing_status = "assigned" AND
   - no activity > 14 days AND
   - owner didn't update in 7 days
2. For each:
   a. Recalculate score (with freshness penalty: -10)
   b. If score still >= threshold: Reassign to queue
   c. If score < threshold: Move to nurture
3. Update routing_status = "recycled"
4. Log: New Routing Log entry
```

## Workflow 6: Nurture Sequence

**Trigger:** Contact enters nurture pipeline

```
1. Enroll in nurture sequence based on:
   - Original source (blog nurture vs competitor nurture)
   - Industry vertical
   - Score at de-escalation
2. Sequence cadence:
   - Week 1: Educational content (blog, case study)
   - Week 2: Social proof (testimonial, case study)
   - Week 3: Product value (feature deep-dive)
   - Week 4: Re-engagement (survey, CTA)
3. After sequence → Re-score:
   - Score increased? → Route to setter
   - No change? → Enter monthly nurture
4. Monthly nurture:
   - Industry newsletter
   - Product updates
   - Event invites
```

## Workflow 7: Attribution Processing

**Trigger:** Deal reaches "Proposal" stage (enough data to attribute)

```
1. Collect all touches for deal contacts:
   - Form submissions (HubSpot forms data)
   - Email interactions (HubSpot email analytics)
   - Ad clicks (via tracked URLs)
   - Events attended (bulk import data)
2. Sessionize: Group touches within 30-min windows
3. Sort by timestamp (ascending)
4. Apply position-based model:
   - First touch: 40%
   - Last touch: 40%
   - Middle touches: 20%
5. Update deal attribution properties
6. Write individual touches to Attribution Touch custom object
```

## Slack Alert Matrix

| Event | Channel | Message | Priority |
|-------|---------|---------|----------|
| New lead routed to setter | #leads-hot | "{Name}, {Company}: score {score}" | Med |
| High-risk deal detected | #deal-risk | "🚩 {Deal} — risk {score}: {flags}" | High |
| Deal won | #sales-wins | "🎉 {Deal} — ${amount} ({motion})" | Low |
| Fulfillment ticket created | #fulfillment | "New ticket: {deal} from {closer}" | Med |
| Lead recycled | #leads-recycle | "{Name} recycled — {reason}" | Low |
| Fulfillment blocked >3d | #fulfillment | "⚠️ {ticket} blocked for {days}d" | High |
