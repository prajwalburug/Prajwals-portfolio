# AI Engineering Playbook

Technical articles, workflows, and patterns I use to build AI-powered GTM systems. Every article includes architecture, code, prompts, runnable examples, and honest limitations.

## Why This Exists

Most AI content is either hype ("AI will replace sales") or trivia ("here's how to prompt for a blog post"). This playbook sits in the middle — engineering decisions, system design, prompt architecture, and production trade-offs when building AI systems that actually ship.

## Articles

| # | Article | What It Covers | Read |
|---|---------|---------------|------|
| 1 | **Building an AI GTM Research Agent** | Multi-step agent pipeline, MCP server design, signal scoring, prompt chains | [Read](articles/gtm-research-agent.md) |
| 2 | **Claude Code Skills Masterclass** | Reusable Skills.md files, portability, skill-to-prompt layering | [Read](articles/claude-code-skills.md) |
| 3 | **How I Built Multi-Step AI Agents** | Orchestrator pattern, context assembly, tool calling, chain handoff | [Read](articles/multi-step-agents.md) |
| 4 | **Production AI Workflow Documentation** | Project structure, MCP config, file organization, README-first development | [Read](articles/production-ai-workflow.md) |

## How to Use This

Each article is self-contained. You can read them in order or jump to what interests you. Code examples are in `code/` and prompts are in `prompts/`.

To run any code example:

```bash
cd code
pip install -r requirements.txt
python <example>.py
```

## The Patterns

These articles document patterns I use across every project:

- **Skills-first development** — Write the skill before the code. The skill is the spec.
- **Self-contained examples** — Every demo runs with `--demo` and `--dry-run` flags. No external dependencies required.
- **Honest limitations** — Every article includes a Limitations section. No system is perfect.
- **Chain handoff** — Agents pass structured JSON, not prose. The next agent reads typed fields.

## License

Feel free to use the patterns. The specific implementations are for demonstration.
