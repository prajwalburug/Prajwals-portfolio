# Founder OS — System Architecture

## Design Principles

1. **Local-first, cloud-backed** — your knowledge lives in markdown on your machine. GitHub is backup and sync, not the source of truth.
2. **Zero recurring cost** — every component has a free tier or is open-source. No monthly bills.
3. **Chat as interface** — Telegram is the front door. No custom dashboard, no web app, no login.
4. **Modules are independent** — each portfolio module works standalone. The OS just routes tasks to them.
5. **Every interaction improves memory** — tasks, results, and decisions are written back to Obsidian. The system compounds.

## Data Flow

```
1. User sends /task "research [company] for outbound"
         │
2. Telegram bot receives message (webhook or polling)
         │
3. Intent classifier identifies: RESEARCH + OUTBOUND
         │
4. Orchestrator selects: GTM Intelligence Platform module
         │
5. Module executes (standalone Python script, —demo or with live data)
         │
6. Result formatted and returned to Telegram
         │
7. Full interaction logged to Obsidian vault:
   - tasks/{date}-research-company.md
   - leads/{company}.md (created/updated)
         │
8. Vault change synced to GitHub
```

## System Components

### Obsidian Vault Structure

```
vault/
├── .obsidian/              # Obsidian config (plugins, themes)
├── decisions/              # Decision records — "why we chose X"
│   ├── 2026-06-hubspot-vs-salesforce.md
│   └── 2026-06-pricing-tier.md
├── meetings/               # Call notes with timestamps
│   ├── 2026-06-20-acme-corp-discovery.md
│   └── 2026-06-19-internal-standup.md
├── leads/                  # Prospect research files
│   ├── acme-corp.md
│   └── techflow-inc.md
├── playbooks/              # Reusable process documents
│   ├── icp-criteria.md
│   ├── outbound-sequence.md
│   └── scoring-rules.md
├── daily/                  # Daily standup / reflection
│   ├── 2026-06-20.md
│   └── 2026-06-19.md
└── tasks/                  # Output from Telegram bot
    ├── 2026-06-20-find-fintech-leads.md
    └── 2026-06-19-research-acme.md
```

### OpenCode Context Engineering

OpenCode loads context from two sources:

1. **`founder-os/SKILL.md`** — defines the agent's persona, available tools, and workflow rules. Loading this skill tells OpenCode:
   - "You are the Founder OS agent"
   - "You have access to these portfolio modules"
   - "You must write task results back to the Obsidian vault"
   - "Use this prompt library for common GTM tasks"

2. **Obsidian vault files** — relevant notes are pulled based on the task. For example, a lead research task pulls `playbooks/icp-criteria.md` and `playbooks/scoring-rules.md` into context before generating output.

### Telegram Bot Architecture

```
                  ┌──────────────────────────┐
                  │     Telegram Bot          │
                  │  (BotFather /token)       │
                  └────────────┬─────────────┘
                               │ HTTP (polling or webhook)
                  ┌────────────▼─────────────┐
                  │  telegram_bot.py          │
                  │  - /task command handler  │
                  │  - Intent classifier      │
                  │  - Mock mode (—demo)      │
                  │  - Real mode (—real)      │
                  └────────────┬─────────────┘
                               │
                  ┌────────────▼─────────────┐
                  │  task_orchestrator.py     │
                  │  - Classifies intent      │
                  │  - Routes to module       │
                  │  - Logs to Obsidian       │
                  └──────────────────────────┘
```

### Composio Integration

Composio provides the bridge between Telegram and external tools:

| Integration | Purpose | Free Tier |
|------------|---------|-----------|
| Telegram trigger | Bot message → Composio workflow | Yes |
| Gmail | Send emails, read threads | Yes |
| HubSpot | Create/update contacts, deals | Yes |
| Slack | Send alerts | Yes |
| GitHub | Commit/results backup | Yes |

The free tier supports a solo founder's daily task volume. No upgrade needed.

## Security Model

| Concern | Approach |
|---------|----------|
| API keys | `.env` file, gitignored. Never committed. |
| Vault access | Local filesystem only. OpenCode reads/writes locally. |
| Telegram token | Stored in `.env`, passed via `--token` flag. |
| Data privacy | All processing is local. No data sent to third-party LLMs unless you configure it. |
| GitHub | Private repo. No secrets in commits. |

## Cost Breakdown

| Service | What You Get | Cost |
|---------|-------------|------|
| Obsidian | Unlimited local notes, graph view, plugins | $0 |
| GitHub | Private repos, actions, pages | $0 |
| OpenCode | Full agent capabilities, skill system | $0 (OSS) |
| Composio | Free tier — monthly task quota for solo founder | $0 |
| Telegram + BotFather | Unlimited bots, messages | $0 |
| Python 3 | All execution | $0 |
| **Total** | | **$0/mo** |

## Recovery & Portability

- **Laptop dies?** Clone GitHub repo, install Obsidian + OpenCode, point at vault. Back in 30 minutes.
- **Switch AI assistants?** OpenCode skills and `.prompt` files are plain markdown. Load into Claude, ChatGPT, Gemini — same context.
- **Switch note apps?** Obsidian stores plain markdown. Import into Anytype, Logseq, Notion, or whatever comes next.
