# GTM Portfolio: Engineering Revenue Systems

**Every system here, I first did by hand.**

I started in 2020 writing Facebook ads, then moved into sales: Instagram DMs and hand-recorded Looms, one prospect at a time. Then cold email infrastructure I set up myself (domains, mailboxes, SPF, DKIM, DMARC, warm-up), run with a team of 5 setters. Then GTM engineering. Now AI-first growth and production AI agents.

This portfolio is the systems version of that work: end-to-end architecture, runnable code, and the thinking behind each design.

## How I think
1. **Do it by hand first, then build the system.** AI doesn't fix a process you don't understand. It scales one you do.
2. **Clean plumbing before clever copy.** The best message dies in spam.
3. **Relevance beats personalisation tokens.** Knowing the prospect's real problem outperformed ten variables.
4. **ICP clarity beats list size.** My worst campaign tried to fix three problems for too many people.
5. **Governed agents.** Every agent has a demo mode, a dry-run mode, and a short list of what it must never touch.
---

## Case Studies

| # | Type | Project | Workflows | Problem | Tech | Code |
|--|------|---------|-----------|---------|------|------|
| 1 | Sample build | **Wati AI-First GTM Engine** | Lead Lifecycle · Pipeline Intelligence · Outbound Detection | Scaling revenue without scaling headcount for a 16K+ customer WhatsApp platform | HubSpot · n8n · Python · LLM · Clay · SQL | [`wati-gtm-engine/`](./wati-gtm-engine) |
| 2 | Infrastructure | **AI Content Studio** | Research · Generation · Repurposing · Brand Compilation | Inconsistent brand voice across LinkedIn, email, and blog | Obsidian · Python · Firecrawl · n8n · Claude/ChatGPT | [`ai-content-studio/`](./ai-content-studio) |
| 3 | Infrastructure | **GTM Intelligence Platform** | Account Research + Deal Intelligence (MEDDIC) | MCP-native AI agents for revenue intelligence | Python · MCP · Claude · PostgreSQL · Clay · Gong | [`gtm-intelligence-platform/`](./gtm-intelligence-platform) |
| 4 | Infrastructure | **GTM Enrichment Pipeline** | Enrichment Waterfall · Email Verification · Scoring · Smartlead Export | Find and enrich decision-makers at B2B SaaS companies for cold outbound | Python · n8n · Clay/Smartlead/Million Verifier patterns | [`gtm-enrichment-pipeline/`](./gtm-enrichment-pipeline) |
| 5 | Infrastructure | **HubSpot Revenue Infrastructure** | Lead Scoring · Routing · Attribution · Deal Risk | Day-to-day lead triage, deal monitoring, and fulfillment handoff for solo founders | HubSpot API · n8n · Python · MCP Bridge | [`hubspot-revenue-infrastructure/`](./hubspot-revenue-infrastructure) |
| 6 | ⚡ Live Built & Used | **Founder OS — Second Brain** | Task Orchestration · Memory Vault · Telegram Bot · Skill System | Zero-cost AI operating system connecting Obsidian, GitHub, OpenCode, Composio, and Telegram into one knowledge layer | Obsidian · GitHub · OpenCode · Composio · Telegram · Python | [`founder-os/`](./founder-os) |
| 7 | ⚡ Live Campaign | **Outbound Campaigns** | Founder-Led Outbound · Agency Lead Gen · AI Personalization · Infrastructure Setup | Three live cold email campaigns from infrastructure to copy to team management | Apollo · Clay · Instantly · Icemail · Google Workspace · Microsoft 365 · Python | [`campaigns/`](./campaigns) |

### 1. Wati AI-First GTM Engine

> **Sample build.** A self-directed design exercise using Wati as the example company. Not a client engagement, and not affiliated with Wati.

**The Problem:** Wati (16,000+ customers, 190+ countries) needed to scale revenue without adding headcount. Lead triage was manual, pipeline health was reactive, and outbound was spray-and-pray. Fragmented tools meant data lived in silos.

**What We Built:** A unified intelligent GTM engine with 7 agents across three workflows:

| Workflow | Agents | What It Does | Why It Matters | 
|----------|--------|-------------|----------------|
| [Lead Lifecycle](./wati-gtm-engine/workflows/lead-lifecycle) | `qualify_lead.py` | Auto-qualifies inbound leads by ICP fit score using 4 weighted factors | Speed to lead drops from hours to minutes |
| [Pipeline Intelligence](./wati-gtm-engine/workflows/pipeline-intel) | `analyze_pipeline.py`, `next_best_action.py` | Daily deal risk scoring (5 factors) + rules-based action recommendations | Catch at-risk deals before they slip |
| [Outbound Detection](./wati-gtm-engine/workflows/outbound-scout) | `scout_signals.py`, `prioritize_outbound.py`, `build_sequence.py` | Scans 4 signal sources, scores accounts, generates multi-channel sequences | Proactive pipeline, not reactive |

**How It Works:**
```
Lead ──► Qualifier (ICP score: industry×size×title×signal) ──► Route to AE / Nurture
Deals ──► Risk Engine (staleness×activity×threading×amount×sentiment) ──► NBA ──► Slack
Signals ──► Scout (jobs/funding/leadership/tech) ──► Prioritizer ──► Builder ──► SDR
```

**Why It Works:**
- Every agent has `--demo` + `--dry-run` modes — reviewers see real output with zero setup
- All n8n workflows are exportable JSON — import into any instance
- Rule-based scoring (no LLM key needed) — runs fully offline
- Modular by design — each workflow operates independently

**Tech Stack:** Python 3 · n8n · SQL · HubSpot · Slack

<span class="tag">Lead Routing</span> <span class="tag">AI Scoring</span> <span class="tag">HubSpot</span> <span class="tag">n8n</span> <span class="tag">Pipeline Analytics</span> <span class="tag">Outbound</span>

➡️ [Full case study →](./wati-gtm-engine)

### 2. AI Content Studio

**The Problem:** Content teams struggle with inconsistent brand voice across channels. Every platform has different rules (LinkedIn char limits, email subject length, blog SEO), but the underlying message should be the same. Without a system, each piece of content requires re-stating brand guidelines from scratch.

**What We Built:** A three-layer content system — research (Firecrawl) → swipe file (Obsidian) → generation (Python agents). A portable `writing-skills.md` compiles brand voice + swipe file patterns + channel rules into a single file that any AI can ingest.

| Agent | What It Does |
|-------|-------------|
| `compile_skills.py` | Brand kit + swipe file → portable `writing-skills.md` |
| `generate_linkedin.py` | LinkedIn post drafts (2 variants, brand-voice) |
| `generate_email.py` | Cold email & newsletter drafts |
| `generate_blog.py` | Blog outline → full draft with SEO metadata |
| `repurpose.py` | One piece → LinkedIn + email + blog variants |
| `research_scout.py` | Firecrawl-powered performance pattern analysis |

**Why It Works:**
- `writing-skills.md` loads into Claude Projects, ChatGPT Custom GPTs, Gemini — one file, any AI
- All agents have `--demo` + `--dry-run` — see real output with zero setup
- Obsidian-native brand vault — no database, no vendor lock-in
- Research-backed: performance patterns feed the swipe file, which feeds generation

**Tech Stack:** Python 3 · Obsidian · Firecrawl · n8n · Claude/OpenAI/Gemini

➡️ [Full case study →](./ai-content-studio)

### 3. GTM Intelligence Platform

**The Problem:** Sales reps waste hours researching accounts before outreach. Data lives in silos — CRM here, enrichment there, signals everywhere. No single view tells a rep "is this worth my time, and what should I say?"

**What We Built:** Two MCP-native agents (Account Research + Deal Intelligence) that automate the full revenue intelligence pipeline — enrichment, signal scoring, MEDDIC analysis, deal health scoring, and next best actions.

**Agent 1 — Account Research Pipeline (7 steps):**
1. CRM context pull (`search_deals`)
2. Firmographic enrichment (`enrich_account` — Clay mock)
3. Web signal search (`search_web`)
4. Weighted intent scoring (funding 3x, exec 2.5x, hiring 2x, tech 1.5x)
5. Competitive intelligence overlay
6. Structured brief + personalized email generation
7. Write-back to file store + database

**Agent 2 — Deal Intelligence Pipeline (8 steps):**
1. Context assembly (deal owner, stage, ACV, ICP from Agent 1)
2. Transcript fetch (`get_transcript` — Gong mock, 5 multi-turn calls)
3. MEDDIC analysis (6 dimensions: Metrics, EB, DC1, DC2, Pain, Champion)
4. Gap detection (dimensions below 5/10, ranked by risk weight)
5. Similar deal search (mock pgvector against 3 closed-won comps)
6. Composite health score (MEDDIC 40%, ICP 20%, velocity 15%, engagement 10%, ACV 10%, comp 5%)
7. Next best action generation (single NBA from top risk-weighted gap)
8. Governed write-back (`_c` custom fields only) + structured Agent 3 handoff

**Why It Works:**
- MCP-native: 9 typed tools via stdio transport — works in any MCP client
- MEDDIC scoring engine with interactive REPL — live recalc on every dimension change
- Composite deal health scoring across 6 weighted factors
- Governed `score_opp` tool: writes `_c` custom fields only, never canonical CRM fields
- Chain handoff between agents via structured JSON — no prose re-parsing
- Portable skills layer: 6 markdown skills + 5 `.prompt` files load into any AI
- All tools support `--demo` + `--dry-run` modes
- Gong mock returns 5 multi-turn calls with full speaker-turn transcripts

**Tech Stack:** Python 3 · MCP SDK · Claude API · PostgreSQL + pgvector · Redis · Clay (mock) · Gong (mock)

➡️ [Full case study →](./gtm-intelligence-platform)

### 4. GTM Enrichment Pipeline

**The Problem:** SDR teams spend hours manually finding decision-makers, guessing email formats, and building lists. Enrichment tools are fragmented — Clearbit here, Apollo there, Million Verifier somewhere else. Without a unified pipeline, data quality drops and outbound campaigns suffer.

**What We Built:** A Clay-inspired enrichment waterfall engine — load 100 companies → find decision-makers → verify emails → score by fit → export to Smartlead.

| Workflow | File | What It Does |
|----------|------|-------------|
| **Enrichment Waterfall** | `workflows/enrichment_waterfall.py` | Clay-style multi-source enrichment with confidence scoring per source |
| **Email Verification** | `workflows/email_verifier.py` | Million Verifier pattern: syntax → MX → SMTP verification pipeline |
| **Scoring Engine** | `workflows/scoring_engine.py` | Weighted lead scoring (ICP 35% + seniority 25% + email 20% + signals 20%) |
| **Smartlead Export** | `workflows/smartlead_format.py` | Smartlead-ready CSV with personalization columns |

**How It Works:**
```
input.csv ──► Enrichment Waterfall (try Source A → B → C) ──► 
Email Verify (syntax → MX → SMTP) ──► 
Score (ICP×Seniority×Email×Signals) ──► 
Route (Active 80+ / Nurture 50+ / Excluded) ──► 
Smartlead CSV
```

**Why It Works:**
- `python demo/run.py` — one-command end-to-end with sample data, no credentials needed
- Same architecture as real Clay workflows: waterfall enrichment, conditional routing, weighted scoring
- Maps directly to production tools: Clay, Smartlead, Million Verifier, Airscale, Apollo
- All scoring is rule-based (no LLM key needed) — runs fully offline
- n8n workflow included for visual editing and scheduling

**Tech Stack:** Python 3 · n8n · Clay/Smartlead/Million Verifier (design patterns)

➡️ [Full case study →](./gtm-enrichment-pipeline)

### 5. HubSpot Revenue Infrastructure

**The Problem:** Solo founders waste 11-15 hours per week on GTM busywork — manually triaging leads, scrubbing deal pipelines, building attribution reports, and chasing fulfillment handoffs. Without a system, every decision requires hunting through 3+ tools.

**What We Built:** A HubSpot-native module that handles the tedious day-to-day GTM tasks for solo founders — lead scoring, routing, attribution, deal risk monitoring, and fulfillment handoff.

| Capability | What It Does | Time Saved |
|------------|-------------|------------|
| **Lead Scoring + Routing** | 4-dimension AI scorer (ICP/Intent/Engagement/Enrichment), 6 priority routing rules, owner assignment with capacity check | 3-4 hrs/wk |
| **Deal Risk Monitoring** | Daily cron scores all open deals, flags risk factors, generates next-best-actions | 2-3 hrs/wk |
| **Attribution** | Position-based model (first 40% / middle 20% / last 40%), campaign ROI tracking | 2-3 hrs/wk |
| **Fulfillment Handoff** | Auto-ticket creation on Closed Won, full deal context attached | 2 hrs/wk |
| **Outbound Signals** | Signal detection → enrichment → route to sequence | 2-3 hrs/wk |

**How It Works:**
```
Inbound lead ──► 4-dimension scorer (0-100) ──► 6 priority rules ──► 
Route to closer/setter/partner/nurture ──► Log to Routing Log ──► Slack alert
```

**Tech Stack:** HubSpot API · n8n · Python 3 · MCP Bridge · Slack

<span class="tag">HubSpot</span> <span class="tag">Lead Scoring</span> <span class="tag">n8n</span> <span class="tag">MCP</span> <span class="tag">Solo Founder</span> <span class="tag">Attribution</span>

➡️ [Full case study →](./hubspot-revenue-infrastructure)

### 6. Founder OS — Second Brain

**The Problem:** Context-switching between 12 tools. CRM here, notes there, Slack scattered, email everywhere. Every decision requires 15 minutes of hunting for information you already have. Most GTM stacks cost $500+/month before you've closed a single deal.

**What We Built:** A zero-cost AI operating system that connects company knowledge, CRM context, meeting notes, workflows, goals, and operational memory into a single knowledge layer — using only open-source and free-tier infrastructure.

| Layer | Tool | What It Does |
|-------|------|-------------|
| **Knowledge Base** | Obsidian | Connected markdown vault, graph view, local-first |
| **Cloud Sync** | GitHub | Version control, backup, portable |
| **Context Engine** | OpenCode | AI agent with skill system, tool definitions, prompt library |
| **Tool Bridge** | Composio (free tier) | Connects Telegram → code modules, external APIs |
| **Chat Interface** | Telegram + BotFather | Mobile-first task entry, /task commands |
| **Execution** | Python 3 | Standalone scripts, all modules —demo mode |

**How It Works:**
```
/ "find fintech Series A leads using HubSpot"
  → Intent classifier: FIND
  → Orchestrator: Enrichment Pipeline module
  → Mock execution (3 leads found: TechFlow, CloudScale, DataBridge)
  → Result returned to Telegram
  → Full log written to Obsidian vault/tasks/
```

**Why It Works:**
- **Zero software cost** — every tool is free-tier or open-source
- **Local-first** — knowledge lives in markdown files, not a proprietary database
- **Composable** — each module operates independently, add/remove without breaking the system
- **Chat-native** — Telegram is already on your phone. No dashboard. Type a task, get a result.
- **Self-improving** — every task writes back to the vault. The system compounds over time.

**Tech Stack:** Obsidian · GitHub · OpenCode · Composio (free) · Telegram · Python 3

<span class="tag">Second Brain</span> <span class="tag">Zero-Cost</span> <span class="tag">Obsidian</span> <span class="tag">OpenCode</span> <span class="tag">Telegram</span> <span class="tag">Composio</span>

➡️ [Full case study →](./founder-os)

### 7. Outbound Campaigns

**The Problem:** Outbound campaigns fail before they start when the fundamentals are wrong -- weak lists kill deliverability, generic copy kills replies, and no infrastructure means emails land in spam. Most SDRs can write emails. Few can own the full stack from infrastructure to copy to team management.

**What We Ran:** Three live campaigns demonstrating full-stack outbound capability:

| Campaign | Target | Volume | Result | Key Skill |
|----------|--------|--------|--------|-----------|
| [Founder-Led Outbound](./campaigns/founder-led-outbound) | B2B SaaS founders, US market | ~2,500 emails | 30+ qualified discovery calls | Content-based personalization |
| [Agency Lead Gen](./campaigns/agency-lead-gen) | Agency owners + service businesses | 10-12K emails | Consistent booking via 5-setter team | Infrastructure + team management |
| [AI Personalization Workflow](./campaigns/ai-personalization-workflow) | Multi-industry | Built once, reused across campaigns | Reduced manual research time 80% | Enrichment-to-personalization pipeline |

**Why It Works:**
- Infrastructure-first approach: Google/MS/Azure mailboxes, automated SPF/DKIM/DMARC, pre-warmed pools -- deliverability handled before a single email is sent
- Personalization by system, not heroics: enrichment data feeds personalization templates, not manual LinkedIn stalking
- Closed-loop optimization: reply analysis and setter feedback feed back into list building and copywriting
- Team leverage: 5 setters managed through structured list handoff, enrichment QA, and booking consistency workflows

**Tech Stack:** Apollo · Clay · Instantly · Icemail · Google Workspace · Microsoft 365 · Python

<span class="tag">Cold Email</span> <span class="tag">Clay</span> <span class="tag">Instantly</span> <span class="tag">Icemail</span> <span class="tag">Deliverability</span> <span class="tag">Team Management</span>

➡️ [Full case studies →](./campaigns)

---

## About This Portfolio

Each case study follows the same structure:

> **The Problem** → **What We Built** → **How It Works** → **Why It Works** → **Tech Stack**

Every workflow has a standalone README so you can read it end-to-end without jumping between files. Code is runnable in `--demo` mode — no credentials needed.

Built by [Prajwal Burug](https://github.com/prajwalburug).
