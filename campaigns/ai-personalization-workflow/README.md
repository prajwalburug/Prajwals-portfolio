# Campaign: AI Personalization Workflow

**The differentiator.** I built an AI-assisted outbound workflow where leads were enriched, researched, and personalized before entering the campaign — no generic first lines. Contextual personalization based on company, role, and online presence.

## The Campaign

| | |
|---|---|
| **Target** | Multi-industry (FinTech, HRTech, Martech, DevOps, Cybersecurity) |
| **Channel** | Cold email (AI-generated personalization layer) |
| **My Role** | Architecture design, enrichment pipeline, personalization logic |

## The Problem

Standard personalization is shallow. "Loved your post about X" or "I see you work at Y" — everyone does this. It takes time but doesn't differentiate. Without a system, personalization quality drops as list size grows.

## What I Built

An enrichment-to-personalization pipeline that generates contextual first lines based on the prospect's company, role, and online presence — before any human touches the list.

### Enrichment Table (Clay-Style Architecture)

Each prospect row enriched across multiple data sources before personalization generation:

| Prospect | LinkedIn | Website | Tech Stack | Recent Signal | Email |
|----------|----------|---------|------------|---------------|-------|
| CEO @ FinTechCo | CRO -> CEO, 8yr tenure | Payment processing, Stripe/AWS/Segment | Stripe, AWS, Segment | Hiring 3 GTM roles | Found (domain pattern) |
| VP Sales @ HRTechInc | 12yr sales leadership, Salesforce alum | HR compliance platform, Series B | HubSpot, Gong, SalesLoft | Spoke at SaaStr 2024 | Found (Apollo) |
| Head of Growth @ MartechPro | Growth Lead @ Amplitude, 5yr | Marketing automation, Series B | Amplitude, Braze, 6sense | Series B announced | Found (Claygent) |
| CRO @ DevOpsStack | 3x founder, PLG advocate | DevOps monitoring, Seed stage | GitHub, Datadog, PagerDuty | Blogged about PLG | Not found |
| CEO @ CyberSecure | 15yr cybersecurity, Ex-Fortinet | Zero-trust security, Seed stage | Cloudflare, Okta, Wiz | Hiring first AE | Found (Hunter) |

**Enrichment Waterfall Priority:**
1. **Hunter.io** — Domain pattern match
2. **Apollo** — LinkedIn-verified contact data
3. **Claygent** — AI web research for hard-to-find contacts
4. **Flag for manual** — When all sources fail, mark for human research

### Personalization Logic

Enrichment data feeds template-based personalization — no API keys needed:

| First Line Type | Example Generated | Data Source |
|----------------|-------------------|-------------|
| Achievement | "Congrats on the Series B — that PLG motion at MartechPro is well positioned for scale" | News/funding signal |
| Content | "Your post on PLG metrics resonated — most Martech teams I talk to are struggling with the same thing" | LinkedIn/twitter content |
| Problem | "Hiring 3 GTM roles at FinTechCo — founders tell me hiring is their #1 bottleneck right now" | Hiring signals + role context |
| Peer | "I've been talking to CROs at PLG SaaS companies who all mention the same pipeline challenge..." | Role + industry + tech stack |

### Before vs After

| | Without Workflow | With Workflow |
|---|---|---|
| Research time per lead | 3 minutes (manual LinkedIn stalking) | < 30 seconds (enrichment feeds templates) |
| Personalization quality | Inconsistent, depends on SDR effort | Consistent, data-driven |
| Scale | Quality drops as list grows | Quality stays flat at any volume |
| Human role | SDR does everything | SDR reviews and approves |
| Reusable | Starts from scratch each campaign | Same pipeline, new data |

## The Results

| Metric | Value |
|--------|-------|
| Research time reduction | ~80% (3 min -> 30 sec) |
| Personalization quality | Consistent at any scale |
| Reusability | Same pipeline applied across multiple campaigns and verticals |
| Interview impact | Shows AI-assisted outbound capability, not just "I send emails" |

## What I Learned

Enrichment data quality determines personalization quality. A bad enrichment source produces bad first lines — always verify before generating. The workflow works best when human review gates exist before sending. Automation handles volume, humans handle context.

## Tech Stack

Clay (enrichment waterfall) -> Python (personalization engine) -> ChatGPT/Claude (copy refinement) -> Instantly (sending)

### Runnable Demo

See [code/personalization_pipeline.py](./code/personalization_pipeline.py) for a `--demo` version that generates enrichment tables and personalized first lines with zero setup. Run it:

```
python code/personalization_pipeline.py --demo
```
