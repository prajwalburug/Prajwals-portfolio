# Building an AI GTM Research Agent

## The Problem

Sales reps spend 2-3 hours researching accounts before sending a single email. They check Crunchbase for funding, LinkedIn for exec changes, G2 for competitor reviews, and the company website for positioning — then manually synthesize all of it into an outreach message. Most reps skip the research entirely because it takes too long, resulting in generic outreach that gets ignored.

**Before this system:** Manual research per account. 45-120 minutes. Reps burn out. Outreach is generic.

## What I Built

A multi-step GTM research agent that automates the full pipeline: web search → signal scoring → brief generation → email drafting. The entire pipeline runs in under 5 seconds.

### Architecture

```
Company Name
    |
    v
Step 1: Web Search        -- search_web() finds funding, exec changes, hiring
    |
    v
Step 2: Signal Scoring     -- score_signals() weights by type x recency
    |                          funding 3.0x, exec 2.5x, hiring 2.0x
    v
Step 3: Brief Generation   -- generate_brief() -> structured account snapshot
    |
    v
Step 4: Email Draft        -- generate_email() -> personalized outreach
    |
    v
JSON Output (brief + email)
```

### Key Design Decisions

- **Weighted signal scoring**: Not all signals are equal. A funding round (3.0x) matters more than a job posting (2.0x). Recency boosts ensure old signals decay naturally.
- **Structured output between steps**: Each step produces typed JSON that the next step reads. No prose parsing between pipeline stages.
- **Prompt templates separate from code**: Prompts live in `.prompt` files, not hardcoded in Python. Swap prompts without changing code.
- **Dry-run mode**: The `--dry-run` flag shows output without writing anything. Critical for testing and demo.

### The Code

The full pipeline is a single Python file with 4 steps:

```python
def run_pipeline(company: str) -> dict:
    signals = search_web(company)        # Step 1
    score = score_signals(signals)       # Step 2
    brief = generate_brief(signals,score) # Step 3
    email = generate_email(brief)        # Step 4
    return {"brief": brief, "email": email}
```

Each step is independently testable. Swap `search_web()` with a real API without changing the other three steps.

**See the full code:** [code/research_agent.py](../code/research_agent.py)

## The Result

Running the agent against a target account produces a complete research brief and personalized email in seconds:

```
$ python code/research_agent.py --company "Meridian Capital Partners" --demo

  Step 1/4: Searching web for Meridian Capital Partners...
    Found 3 signals
  Step 2/4: Scoring signals...
    ICP Score: 70/100 (HIGH)
  Step 3/4: Generating brief...
  Step 4/4: Drafting email...

  Meridian Capital Partners
  ==================================================
  ICP Fit Score:  70/100  (HIGH)
  Signals Found:  3

  Top Signals:
    => Meridian Capital Partners Raises $42M Series B
       Led by Accel. Funds earmarked for GTM expansion.
    => Meridian Capital Partners Hires Sarah Chen as CFO
       New CFO reviews vendor contracts in first 90 days.
    => Meridian Capital Partners Hiring VP of Operations
       Scale-up hire. Suggests infrastructure investment.

  Recommended Angle:
    Operations efficiency play — post-funding companies
    invest in infrastructure. New CFO is entry point.

  Draft Email:
    Subject: Congrats on the Meridian Capital Partners growth
    I noticed Meridian has been making moves...
```

### Scoring Engine Detail

The signal scoring uses a weighted model with recency boost:

| Signal Type | Base Weight | Recency Boost (7d) | Example Score |
|-------------|-------------|-------------------|---------------|
| Funding | 3.0x | 2.0x | 90/100 |
| Exec Change | 2.5x | 1.5x | 60/100 |
| Hiring | 2.0x | 1.5x | 60/100 |

ICP Score = (sum of weighted scores) / signal count, normalized to 0-100.

## Limitations

- **Mock data**: The current implementation uses fixture data. Replacing `search_web()` with Firecrawl or Exa API is the next step.
- **Single-shot**: No conversation or follow-up research. It runs once and produces output.
- **No memory**: If you research the same company twice, there's no context from the previous run.
- **Template-based email**: The email draft is a template with company name filled in. Production versions use LLM-generated copy.

## Improvements

- Replace mock search with real APIs (Firecrawl for web, Clearbit for enrichment)
- Add pgvector memory for company embeddings (no redundant research)
- LLM-based email generation with brand voice customization
- Multi-language support for international outbound
- Webhook trigger on new signal detection (auto-research when a funding round drops)

---

*Code: [code/research_agent.py](../code/research_agent.py) | Prompt: [prompts/research.prompt](../prompts/research.prompt), [prompts/email-draft.prompt](../prompts/email-draft.prompt)*
