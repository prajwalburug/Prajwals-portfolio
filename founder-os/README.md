# Founder OS — AI-Powered Operating System for Solo GTM

An intelligent operating system that connects company knowledge, CRM context, meeting notes, workflows, goals, and operational memory into a centralized knowledge layer. Built entirely at zero software cost using open-source tools and free-tier infrastructure.

```
                    ┌──────────────────────────────────────────┐
                    │            Telegram (Chat Interface)      │
                    │   /task "find fintech leads"              │
                    │   /task "summarize yesterday's calls"     │
                    └────────────────┬─────────────────────────┘
                                     │
                    ┌────────────────▼─────────────────────────┐
                    │       Composio (Free API)                │
                    │   Routes tasks, bridges tools            │
                    └────────────────┬─────────────────────────┘
                                     │
                    ┌────────────────▼─────────────────────────┐
                    │       OpenCode (Context Engine)          │
                    │   Skills · Prompts · Tool definitions    │
                    │   Remembers who you are, how you work    │
                    └──────┬─────────────────┬─────────────────┘
                           │                 │
              ┌────────────▼──────┐  ┌───────▼──────────────┐
              │  Obsidian Vault   │  │  Portfolio Modules    │
              │  (Knowledge Base) │  │  HubSpot · GTM Intel  │
              │  Notes, decisions │  │  Content · Enrichment │
              │  meeting logs     │  │  (code executors)     │
              └────────┬─────────┘  └────────┬──────────────┘
                       │                     │
              ┌────────▼─────────────────────▼──────────┐
              │         GitHub (Cloud + Version Control)  │
              │  Obsidian vault backup                    │
              │  Portfolio module code                    │
              └──────────────────────────────────────────┘
```

## The Stack — All Free

| Layer | Tool | Why | Cost |
|-------|------|-----|------|
| Knowledge Base | **Obsidian** | Connected markdown notes, graph view, local-first | $0 |
| Cloud Sync | **GitHub** | Version control, backup, portable | $0 |
| Context Engine | **OpenCode** | AI agent with skill system, tool definitions, prompts | $0 (OSS) |
| Tool Bridge | **Composio** | Free-tier API, connects Telegram → code modules | $0 |
| Chat Interface | **Telegram** | BotFather bot, mobile-first task entry | $0 |
| Execution | **Python 3** | All modules are self-contained scripts | $0 |

## The Architecture

### 1. Memory Layer (Obsidian)

The vault is organized by function:

```
vault/
├── decisions/        # Why we chose X over Y
├── meetings/         # Call notes, decisions, action items
├── leads/            # Prospect research, signal logs
├── playbooks/        # ICP criteria, scoring rules, messaging
├── system/           # This architecture doc, config
└── daily/            # Standup notes, wins, blockers
```

Every module writes back to the vault — meeting summaries, lead research, task completions. Over time the vault becomes a self-building knowledge graph of your business.

### 2. Context Engine (OpenCode)

OpenCode provides:
- **Skill system** — reusable instruction sets (this repo includes an installable `SKILL.md`)
- **Prompt library** — `.prompt` files for common GTM tasks
- **Tool definitions** — typed functions that call portfolio modules
- **Context windowing** — pulls relevant vault notes before generating

The `SKILL.md` in this directory loads the complete Founder OS context: who you are, how you work, which modules exist, what each does.

### 3. Tool Bridge (Composio)

Composio's free tier connects Telegram to the code modules:
- Telegram webhook → Composio trigger → Python executor → result back
- Supports OAuth for Gmail, HubSpot, Slack when needed
- Free tier: reasonable monthly task limit for solo founder

### 4. Chat Interface (Telegram + BotFather)

Create a bot via [BotFather](https://t.me/botfather), get a token, point it at `telegram_bot.py`. Then:

```
/task find fintech companies using HubSpot, Series A+ funded
/task what deals are at risk this week?
/task save this insight from today's call
/task generate a cold email for [company]
```

The bot classifies intent, routes to the right module, and returns results.

### 5. Execution Layer (Portfolio Modules)

| Module | What It Does | Location |
|--------|-------------|----------|
| HubSpot Revenue Infrastructure | Lead scoring, routing, attribution | `../hubspot-revenue-infrastructure/` |
| GTM Intelligence Platform | Account research, MEDDIC scoring, deal intel | `../gtm-intelligence-platform/` |
| AI Content Studio | Content generation across channels | `../ai-content-studio/` |
| GTM Enrichment Pipeline | Enrichment waterfall, email verification | `../gtm-enrichment-pipeline/` |

## Why This Works

1. **Zero software cost** — every tool is free-tier or open-source. The only cost is your time designing the architecture.
2. **Local-first** — your knowledge lives in markdown files, not a proprietary database. GitHub is backup, not primary storage.
3. **Composable** — each module operates independently. Add or remove without breaking the system.
4. **Chat-native** — Telegram is already on your phone. No dashboard to log into. Type a task, get a result.
5. **Self-improving** — every task completion writes back to the vault. The system learns as you use it.

## Quick Start

```bash
# 1. Run the demo (no setup needed)
python code/demo.py --demo

# 2. Run the Telegram bot (mock mode)
python code/telegram_bot.py --demo

# 3. Real mode — create a bot, set your token
python code/telegram_bot.py --real --token YOUR_BOT_TOKEN

# 4. Load the skill into OpenCode
# Copy SKILL.md to your .opencode/skills/ or load via config
```

## Founding Story

I designed the Founder OS because I was tired of context-switching between 12 tools. CRM here, notes there, Slack somewhere else, email scattered. Every time I needed to make a decision, I spent 15 minutes hunting for information I already had.

The insight was simple: **knowledge doesn't need more tools. It needs better architecture.** A local-first vault (Obsidian), a context-aware AI layer (OpenCode), a chat interface I already use (Telegram), and a tool bridge (Composio) — connected with minimal glue code and zero recurring cost.

The system I'm most proud of isn't any single module. It's the architecture that makes them all work together without requiring a single paid subscription.
