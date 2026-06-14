# How I Built Multi-Step AI Agents

## The Problem

Single-prompt agents are fragile. Ask an LLM to "research this company and score the deal" and it tries to do everything in one shot — hallucinating data, skipping steps, and producing unstructured output. When something fails, you can't tell which step broke.

**Before this system:** One-shot prompts with unpredictable quality. No observability. No partial failure recovery.

## What I Built

A multi-agent orchestration pattern where each agent handles one responsibility, passes structured output to the next, and can fail independently.

### Architecture

```
User Input: "Score Meridian Capital"
         |
         v
Agent 1: Account Research
  - search_web() for signals
  - enrich_account() for firmographics
  - Output: { company, icp_score, signals[] }
         |
    structured JSON handoff
         |
         v
Agent 2: Deal Intelligence
  - score_dimensions() for MEDDIC
  - detect_gaps() for dimensions < 5/10
  - generate_nba() from top gap
  - Output: { health_score, gaps[], nba_text }
         |
    structured JSON handoff
         |
         v
Agent 3: Next Actions
  - Reads typed fields directly
  - No prose re-parsing needed
```

### Key Pattern: Chain Handoff

The critical design decision is **how agents communicate**. The wrong way: Agent 1 writes a paragraph, Agent 2 has to extract meaning from it. The right way: structured JSON with typed fields.

```python
# Agent 2 output — typed fields, no prose
handoff = {
    "source_agent": "agent2_deal_intel",
    "target_agent": "agent3_next_actions",
    "company": "Meridian Capital Partners",
    "health_score": 70,          # int
    "health_label": "at_risk",   # string enum
    "meddic_completeness": 53,   # int
    "gaps": ["economic_buyer"],  # string[]
    "top_gap": "economic_buyer", # string
    "nba_text": "Ask Marcus to arrange EB intro...",
    "warnings": ["Competitor actively engaged"],
}
```

Agent 3 reads `health_score` as an integer, `gaps` as an array, `nba_text` as a string. No regex parsing. No "extract the gap from this paragraph."

### Pipeline Structure

Each agent follows the same interface:

```python
def agent(pipeline_input: dict) -> dict:
    """One agent, one responsibility. Input and output are JSON."""
    result = do_work(pipeline_input)
    return {"output": result, "errors": [], "metadata": {}}
```

This lets you:

- **Test each agent independently** — `python test.py agent1`
- **Route around failures** — if Agent 1 errors, skip to a fallback
- **Log every step** — each agent's input and output are recorded

## The Result

Running the pipeline produces a complete deal scorecard with chain handoff:

```
$ python code/agent_orchestrator.py --company "Meridian Capital" --demo

  Agent 1: Researching Meridian Capital...
    ICP: 87/100 | Signals: 3
  Agent 2: Scoring deal...
    Health: 61/100 (at_risk)
    Gaps: ['metrics', 'decision_process']
    NBA: Deliver structured ROI document with payback...
  Handoff: Building Agent 3 payload...
    -> Agent 3 receives: 13 typed fields, no prose re-parsing

Handoff Payload:
{
  "company": "Meridian Capital Partners",
  "health_score": 61,
  "health_label": "at_risk",
  "meddic_completeness": 61,
  "gaps": ["metrics", "decision_process"],
  "top_gap": "metrics",
  "nba_text": "Deliver structured ROI document...",
  "nba_action": "Build ROI doc",
  "warnings": []
}
```

### What Makes This Production-Ready

- **Independent scaling**: Agent 1 (research) runs on every new account. Agent 2 (scoring) only on qualified deals. Different cadences, same pipeline.
- **Observable by design**: Every step's input and output is logged. Debugging is "check the JSON at step 2."
- **Testable in isolation**: Each agent has a `--dry-run` mode that shows what it would do.
- **Graceful degradation**: If enrichment fails, the agent scores with partial data and flags the gap.

## Limitations

- **Sequential latency**: Each agent waits for the previous to complete. Total time = sum of all agents. Parallelism would help for independent steps.
- **No rollback**: If Agent 3 discovers bad data from Agent 1, there's no mechanism to re-run Agent 1.
- **Fixed pipeline shape**: Adding or removing agents requires code changes. A DAG-based orchestrator would be more flexible.
- **No streaming**: Output appears only when all agents complete. For long-running pipelines, streaming intermediate results would improve UX.

## Improvements

- Parallel agent execution for independent steps (research + enrichment at the same time)
- DAG-based pipeline definition (YAML config instead of hardcoded steps)
- Event-driven re-scoring: when a new signal arrives, re-trigger only the affected agents
- Human-in-the-loop: pause pipeline when a confidence threshold isn't met, ask for human input
- Cache layer: if Agent 1 already researched this company today, skip it

---

*Code: [code/agent_orchestrator.py](../code/agent_orchestrator.py)*
