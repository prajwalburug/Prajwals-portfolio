# Production AI Workflow Documentation

## The Problem

Most AI projects look great in a Jupyter notebook and fall apart in production. Files are scattered, dependencies are undocumented, configuration is mixed with code, and nobody knows how to run the thing. When someone new joins the project, they spend a week figuring out the structure.

**Before this system:** Ad-hoc file organization. No README. No way to run without asking the original developer.

## What I Built

A project structure designed for production AI systems, applied to the GTM Intelligence Platform. The structure separates code, data, prompts, skills, and configuration into independent layers.

### Project Structure

```
gtm-intelligence-platform/
  code/                    # All executable code
    agent.py               # Agent orchestrator
    agent2.py              # Agent 2 orchestrator
    mcp_server.py          # MCP server (9 tools)
    signal_scorer.py       # Weighted signal scoring
    meddic_scorer.py       # MEDDIC analysis + interactive CLI
    deal_scorer.py         # Composite deal health scoring
    clay_mock.py           # Clay enrichment mock
    gong_mock.py           # Gong transcript mock
    seed_data.py           # Demo data generator
  skills/                  # Portable agent instruction files
    account-research.md    # Research pipeline skill
    signal-scoring.md      # Signal weighting skill
    meddic-analysis.md     # MEDDIC extraction skill
    deal-score.md          # Deal health score skill
    next-action.md         # NBA generation skill
  prompts/
    research.prompt        # Search and enrichment prompt
    summarize.prompt       # Content compression prompt
    email-draft.prompt     # Outreach email prompt
    meddic-extract.prompt  # MEDDIC extraction prompt
    coaching-note.prompt   # Rep coaching prompt
  data/
    fixtures/              # Sample data for demo
      clay-accounts.json
      gong-calls.json
    schema.sql             # PostgreSQL schema
    seed.sql               # Demo data seed
  mcp.json                 # Claude Code MCP config
  .env.example             # Environment template
  requirements.txt         # Python dependencies
  README.md                # This file
```

### Design Principles

**1. Separation of concerns.** Code doesn't contain prompts. Prompts don't contain data. Data doesn't contain configuration. Each layer can change independently.

**2. README-first development.** The README is written first, before any code. It defines what the system does, how to run it, and what the architecture looks like. If you can't describe it in a README, you don't understand it well enough to build it.

**3. Self-documenting code every file has a docstring with usage examples.** Every function has a typed signature. Every tool has an input schema.

**4. Demo mode in every script.** Every Python script supports `--demo` and `--dry-run` flags. Reviewers see real output without setting up a database.

```python
# Every script follows this pattern
def main():
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    data = run_pipeline(args.company, demo=True)
    if args.dry_run:
        print(json.dumps(data, indent=2))
    print(format_demo_output(data))
```

### MCP Server Configuration

The MCP (Model Context Protocol) server exposes tools via stdio transport. Any MCP-compatible client can use them:

```json
{
  "mcpServers": {
    "gtm-intelligence": {
      "command": "python",
      "args": ["code/mcp_server.py"]
    }
  }
}
```

**9 tools** registered in the server:

| Tool | What It Does | Used By |
|------|-------------|---------|
| search_web | Search news, jobs, reviews | Agent 1 |
| enrich_account | Firmographic enrichment (mock) | Agent 1 |
| get_signals | Intent signals + ICP score | Agent 1 |
| search_deals | CRM deal lookup | Agent 1, 2 |
| summarize_text | Long content compression | Agent 1 |
| generate_email | Outreach email draft | Agent 1 |
| get_transcript | Gong call transcripts | Agent 2 |
| score_opp | MEDDIC + health + NBA | Agent 2 |
| search_similar_deals | Closed-won deal comparison | Agent 2 |

## The Result

The structure enables:

- **Zero-setup demos**: `python code/agent.py --demo --dry-run` produces real output with no database
- **Independent layer evolution**: prompts change without code changes, skills update without touching the server
- **Immediate onboarding**: a new engineer reads the README, runs the dry-run, and understands the full system in 5 minutes
- **CI/CD readiness**: the project structure maps cleanly to a deployment pipeline (code layer → container, data layer → volume, config layer → env vars)

### The README-first Cycle

```
Write README → Define architecture → Create folder structure
    → Write stub code → Fill in implementation → Run dry-run
    → Update README with screenshots → Push
```

The README documents what the system *should do* before the code exists. The implementation proves or disproves the README. If the implementation diverges, one of them is wrong.

## Limitations

- **Flat structure works for monorepos only**: Multi-repo systems need a different approach (shared libs, package management).
- **No CI/CD in the project itself**: The structure is designed for CI but doesn't include pipelines. GitHub Actions config would be a natural addition.
- **Mock data has drift risk**: If the real API shape changes, the mocks become misleading. Regular validation against real APIs is needed.
- **Skill files are unversioned**: No changelog, no migration path when a skill's output format changes.

## Improvements

- Add GitHub Actions CI (lint, test, type-check on every PR)
- Add Dockerfile and docker-compose for containerized deployment
- Add API contract tests that validate mocks match real API schemas
- Add automated schema migration for data layer changes
- Add makefile or taskfile for common operations (setup, test, demo, deploy)

---

*See the full project: [gtm-intelligence-platform/](../gtm-intelligence-platform/)*
