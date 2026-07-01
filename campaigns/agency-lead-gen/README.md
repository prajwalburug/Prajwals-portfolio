# Campaign: Agency Lead Generation

**Volume play with team management.** At MultiplyClients, I ran outbound campaigns targeting agency owners and service businesses, managing a team of 5 setters consistently booking calls.

## The Campaign

| | |
|---|---|
| **Target** | Agency owners and service-based business owners (marketing, creative, digital, consulting) |
| **Channel** | Cold email |
| **Volume** | 10-12K emails across campaigns |
| **My Role** | List strategy, enrichment, copy, infrastructure, team management (5 setters) |
| **Team Workflow** | List handoff process, enrichment QA, copy review, booking consistency checks |

## The Execution

1. **List Building** — Built prospect lists targeting agency owners by vertical (marketing, creative, digital, consulting)
2. **Enrichment (Clay + Apollo)** — Contact data, firmographics, tech stack detection for agency tools
3. **CRM Hygiene** — Clean data maintained throughout, deduplication, contact status tracking
4. **Infrastructure Setup** — Mailboxes, DNS, warm-up, health monitoring (detailed below)
5. **Campaign Launch (Instantly)** — Multi-sequence setup per vertical with proper sending limits
6. **A/B Testing** — Subject lines, CTAs, opening lines tested systematically across campaigns
7. **Deliverability Monitoring** — Daily bounce rate checks, spam placement, mailbox health per domain
8. **Team Management** — 5 setters: quality assurance on enrichment and copy, structured handoff workflow, booking consistency, feedback loop from setter calls back to messaging

## Infrastructure Setup

Cold email deliverability is the foundation. Most SDRs skip this — I treat it as infrastructure.

### The Stack

| Component | Solution | Cost |
|-----------|----------|------|
| Mailbox Provider | Google Workspace Starter | $2.5/mailbox |
| Mailbox Provider | Microsoft 365 Business | $2.5/mailbox |
| Enterprise | Azure Infrastructure (100MB/domain) | $30 |
| IMAP/SMTP | Dedicated IP for high-volume sending | $18 |
| Management | Icemail | Included in mailbox pricing |

### Setup Workflow

```
Buy domains (multiple, aged preferred)
  -> Configure DNS (SPF, DKIM, DMARC records)
  -> Provision mailboxes (Google / Microsoft / Azure)
  -> Connect to Icemail management
  -> Pre-warm mailboxes (graduated ramp-up over 2-3 weeks)
  -> Health monitoring period
  -> Export to Instantly ready-to-send
```

### DNS Configuration

Every domain configured with proper authentication:
- **SPF** — Authorized sending sources listed
- **DKIM** — Email signing for tamper detection
- **DMARC** — Policy enforcement (monitor -> quarantine -> reject)
- **MX** — Mail routing
- **Reverse DNS** — IP-to-domain resolution for dedicated sending IPs

### Mailbox Strategy

- Multiple mailboxes per domain (3-5)
- Multiple domains per campaign (5-10)
- Rotating send patterns — no single mailbox exceeds 30-40 emails/day
- Pre-warmed before campaign launch — graduated ramp over 2-3 weeks
- Daily health monitoring: bounce rate < 2%, spam rate < 0.1%, inbox placement > 95%

### Health Monitoring

| Metric | Target | Action if Exceeded |
|--------|--------|-------------------|
| Bounce Rate | < 2% | Pause sending, verify list quality |
| Spam Complaints | < 0.1% | Review content, remove low-quality segments |
| Inbox Placement | > 95% | Check DNS config, mailbox reputation |
| Reply Rate | > 2% | Test new messaging angles |

### Team + Infrastructure Integration

The 5 setters were part of the quality loop:

1. **Setter feedback on lead quality** -> Enrichment refinement
2. **Call recordings** -> Objection analysis -> Copy updates
3. **Booking patterns** -> List segmentation adjustments
4. **List handoff workflow** -> Enrichment QA -> Copy review -> Booking consistency checks

## The Results

| Metric | Value |
|--------|-------|
| Total emails sent | 10-12K across campaign verticals |
| Team output | Consistent booking from 5-person setter team |
| Deliverability | > 95% inbox placement maintained throughout |
| Improvement | Reply rates improved through systematic A/B testing |
| Efficiency | Team scaled without proportional increase in list waste |

## What I Learned

**Infrastructure is invisible when it works, catastrophic when it doesn't.** A well-configured delivery system makes the difference between a campaign that generates meetings and one that lands in spam. By owning infrastructure alongside copy and list building, I could diagnose issues faster and maintain consistent performance.

**ICP clarity beats list size.** An early version targeted too broadly. Narrowing to specific agency verticals with separate sequences improved engagement significantly.

## Tech Stack

Apollo -> Clay -> Icemail -> Google Workspace / Microsoft 365 -> Instantly -> CRM
