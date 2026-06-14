# Claude Code Skills Masterclass

## The Problem

Every time you work with an AI coding assistant, you re-explain context: "Research this account. Here's how scoring works. Here's the output format I want." This repetition wastes tokens and produces inconsistent results. The rep says "score this deal" and the assistant doesn't know what scoring means.

**Before this system:** Each session starts from scratch. No institutional knowledge. Inconsistent outputs. Token waste.

## What I Built

A portable skills layer: reusable `.md` files that define how an agent should behave for specific tasks. Each skill is a complete instruction set written in a format any AI agent can ingest.

### Anatomy of a Skill

A skill file has 4 sections:

```
# Skill: Name

## When to Use
- Trigger conditions (when does this activate?)

## Pipeline
- Ordered steps the agent follows
- Each step maps to a specific tool call
- No skipping steps

## Output Format
- Structured JSON schema

## Rules
- Hard constraints (e.g., "never fabricate data")
```

### Real Example: Signal Scoring Skill

```markdown
# Skill: Signal Weighting & Scoring

## Weight Table

| Signal Type | Base Weight | Why |
|-------------|-------------|-----|
| funding | 3.0x | Capital availability drives spending |
| executive_change | 2.5x | New leadership reviews existing vendors |
| hiring | 2.0x | Team build-out signals investment |
| tech_adoption | 1.5x | Stack changes create displacement |

## Recency Boost

| Age | Boost |
|-----|-------|
| <= 7 days | 2.0x |
| 8-30 days | 1.5x |
| 31-60 days | 1.2x |

## Score Interpretation

| Score | Priority | Action |
|-------|----------|--------|
| 80-100 | HIGH | Contact immediately |
| 50-79 | MEDIUM | Nurture with content |
| 0-49 | LOW | Monitor only |
```

### How Skills Integrate with Prompts

Skills and prompts form a two-layer system:

```
Skill (markdown)              Prompt (.prompt file)
    |                              |
    v                              v
"What to do"                 "How to do this specific task"
Pipeline definition          LLM instruction template
Step ordering                Context injection ({{company}})
Rules and constraints        JSON output schema
```

A skill might say "extract MEDDIC from the transcript" while the prompt says "here's exactly how to score each of the 6 dimensions."

## The Result

Skills enabled me to build a GTM platform where:

1. **New agents onboard instantly** — add a skill file, the agent knows the pipeline
2. **Outputs are consistent** — every research brief has the same JSON shape
3. **Non-technical team updates behavior** — edit a markdown file instead of rewriting code
4. **Portable between AI platforms** — the same skill loads into Claude Code, Cursor, or OpenCode

### Skill Library Example

From the GTM Intelligence Platform, the skills layer covers 6 distinct capabilities:

| Skill | Purpose | Steps |
|-------|---------|-------|
| Account Research | Full account research | 7 steps from CRM to email |
| Signal Scoring | Weight signal types | Weight table + recency boost |
| Brief Generation | Format research output | JSON schema |
| MEDDIC Analysis | Extract MEDDIC from calls | 6 dimensions, gap detection |
| Deal Health Scoring | Composite deal health | 6-factor weighted engine |
| Next Best Action | Gap-to-NBA translation | Risk-weighted ranking |

Each skill follows the same structure. Each skill is independently maintainable.

## Limitations

- **No versioning**: Skills don't have version numbers. You overwrite in place.
- **No composition**: A skill can't "import" another skill. You copy shared rules.
- **Prompt drift**: As prompts evolve, old outputs may differ from new ones. No diff tool for prompts.
- **Format-specific**: Designed for Claude Code's skill format. Not directly portable to GPTs or Gemini.

## Improvements

- Add semantic versioning to skills (v1, v2 in filename or YAML frontmatter)
- Build a skills registry so agents auto-discover relevant skills
- Add validation scripts that test skills produce consistent outputs
- Create platform-agnostic format that converts to Claude/Cursor/Gemini formats

---

*See the actual skills used in the GTM Intelligence Platform: [skills/](../gtm-intelligence-platform/skills/)*
