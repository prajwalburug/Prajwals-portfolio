"""
Founder OS — Task Orchestrator

Classifies incoming task descriptions and routes them to the
appropriate portfolio module.

Intent taxonomy:
  RESEARCH   — Account/company research → GTM Intelligence Platform
  FIND       — Lead prospecting, signal detection → Enrichment Pipeline
  SCORE      — Deal/lead scoring → HubSpot Revenue Infrastructure
  CONTENT    — Email/message generation → AI Content Studio
  SAVE       — Memory/insight storage → Obsidian vault
  RISK       — Deal health check → HubSpot Revenue Infrastructure

Usage:
    python code/task_orchestrator.py —demo
    python code/task_orchestrator.py —demo —message "find fintech Series A leads"
"""

import argparse
import json
import sys
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


# ———————————————————————————————————
# Data structures
# ———————————————————————————————————

@dataclass
class TaskRequest:
    raw_text: str
    user_id: str
    source: str              # "telegram", "cli", "api"
    timestamp: str
    context: Optional[str] = None


@dataclass
class ModuleInfo:
    name: str
    path: str
    description: str
    capabilities: list[str]


@dataclass
class TaskResult:
    intent: str
    module: str
    message: str
    details: Optional[str] = None
    vault_path: Optional[str] = None
    error: Optional[str] = None


# ———————————————————————————————————
# Intent classifier
# ———————————————————————————————————

KEYWORDS = {
    "research": ["research", "investigate", "look up", "analyze", "brief me on"],
    "find": ["find", "discover", "prospect", "hunt", "look for", "search for", "identify"],
    "score": ["score", "evaluate", "rate", "assess", "qualify"],
    "content": ["generate", "write", "draft", "create", "compose", "email", "sequence"],
    "save": ["save", "remember", "store", "log", "note", "capture", "insight"],
    "risk": ["risk", "at risk", "stalled", "health", "danger", "flag"],
    "summary": ["summarize", "summary", "recap", "digest", "tl;dr"],
}


def classify_intent(text: str) -> str:
    """Classify task text into one of the known intents by keyword matching.

    Returns the best-matching intent, or "unknown".
    Scores by how early in the text a keyword appears.
    """
    text_lower = text.lower()
    best_intent = "unknown"
    best_position = len(text_lower)

    for intent, keywords in KEYWORDS.items():
        for kw in keywords:
            pos = text_lower.find(kw)
            if pos != -1 and pos < best_position:
                best_intent = intent
                best_position = pos

    return best_intent


# ———————————————————————————————————
# Module registry
# ———————————————————————————————————

AVAILABLE_MODULES: list[ModuleInfo] = [
    ModuleInfo(
        name="GTM Intelligence Platform",
        path="../gtm-intelligence-platform/",
        description="Account research, enrichment, MEDDIC scoring, deal intelligence",
        capabilities=["research", "score"],
    ),
    ModuleInfo(
        name="HubSpot Revenue Infrastructure",
        path="../hubspot-revenue-infrastructure/",
        description="Lead scoring, routing, attribution, deal risk monitoring",
        capabilities=["find", "score", "risk"],
    ),
    ModuleInfo(
        name="AI Content Studio",
        path="../ai-content-studio/",
        description="Content generation across LinkedIn, email, blog",
        capabilities=["content"],
    ),
    ModuleInfo(
        name="GTM Enrichment Pipeline",
        path="../gtm-enrichment-pipeline/",
        description="Enrichment waterfall, email verification, Smartlead export",
        capabilities=["find", "research"],
    ),
]


def find_module(intent: str) -> Optional[ModuleInfo]:
    """Find the best module for this intent."""
    # Try exact capability match first
    for mod in AVAILABLE_MODULES:
        if intent in mod.capabilities:
            return mod

    # Fallback: module with most matching capabilities
    matches = [(mod, len(set(mod.capabilities) & {intent})) for mod in AVAILABLE_MODULES]
    matches.sort(key=lambda x: x[1], reverse=True)
    if matches and matches[0][1] > 0:
        return matches[0][0]

    return None


# ———————————————————————————————————
# Task orchestrator
# ———————————————————————————————————

class TaskOrchestrator:
    """Receives a task, classifies intent, routes to module."""

    def __init__(self, demo_mode: bool = True):
        self.demo_mode = demo_mode
        self.task_history: list[dict] = []

    def execute(self, request: TaskRequest) -> TaskResult:
        intent = classify_intent(request.raw_text)
        module = find_module(intent)

        if not module:
            return TaskResult(
                intent=intent,
                module="none",
                message="Could not determine which module should handle this task.",
                details=f"No module supports intent '{intent}'.",
            )

        result = self._execute_on_module(intent, module, request)
        self.task_history.append({
            "intent": intent,
            "module": module.name,
            "raw_text": request.raw_text,
            "timestamp": request.timestamp,
        })
        return result

    def _execute_on_module(self, intent: str, module: ModuleInfo, request: TaskRequest) -> TaskResult:
        """Simulate execution against the target module.

        In —demo mode, returns mock results. In —real mode,
        this would shell out to the module's code.
        """
        if self.demo_mode:
            return self._mock_execution(intent, module, request)

        # Real mode — execute the module
        return self._real_execution(module, request)

    def _mock_execution(self, intent: str, module: ModuleInfo, request: TaskRequest) -> TaskResult:
        details = ""
        message = ""

        if intent == "research":
            company = request.raw_text.replace("research", "").strip() or "target company"
            details = (
                f"Company: {company}\n"
                f"Industry: Fintech\n"
                f"Employees: 150\n"
                f"Funding: $15M Series A\n"
                f"Tech Stack: HubSpot, Stripe, Snowflake\n"
                f"ICP Score: 85/100\n"
                f"Decision Maker: Sarah Miller (CTO)"
            )
            message = f"Research complete for {company}. Score: 85/100 — strong fit."

        elif intent == "find":
            details = (
                f"Found 3 companies matching criteria:\n"
                f"1. TechFlow Inc — Series A, HubSpot, 180 emp — Score 92\n"
                f"2. CloudScale — Series B, HubSpot + Snowflake, 320 emp — Score 88\n"
                f"3. DataBridge — Seed, HubSpot, 45 emp — Score 62"
            )
            message = "Found 3 matching leads. Top: TechFlow Inc (Score 92)."

        elif intent == "score":
            details = (
                f"MEDDIC Score: 7.2/10\n"
                f"  Metrics: 8 | EB: 6 | DC1: 7 | DC2: 5 | Pain: 9 | Champion: 8\n"
                f"Risk Score: 35/100 (low risk)\n"
                f"Next Action: Schedule champion check-in before quarterly review"
            )
            message = "Deal scored: MEDDIC 7.2/10, Risk 35/100. No immediate flags."

        elif intent == "content":
            details = (
                f"Subject: Your AI GTM Stack — 1 thing most founders miss\n\n"
                f"Hi {{first_name}},\n\n"
                f"Most founders building GTM stacks focus on tool selection —\n"
                f"which CRM, which enrichment, which dialer. The thing that\n"
                f"actually determines whether leads convert is the layer\n"
                f"between those tools: the scoring + routing logic.\n\n"
                f"Happy to share a short Loom walking through how we\n"
                f"structure this. No sales pitch — just the framework.\n\n"
                f"Best,\nPrajwal"
            )
            message = "Cold email draft generated. 4 sentences, CTA: asset-based."

        elif intent == "save":
            details = "Insight saved to decisions/2026-06-20-task-save.md"
            message = "Saved. This insight will be available in future context windows."

        elif intent == "risk":
            details = (
                "Deals at risk:\n"
                "1. CloudScale — Stalled 18d, Risk 72/100\n"
                "   NBA: Send executive summary, schedule checkpoint\n"
                "2. DataBridge — No champion identified, Risk 55/100\n"
                "   NBA: Identify economic buyer\n"
                "3. TechFlow — No activity 7d, Risk 35/100\n"
                "   NBA: Review progress, update notes"
            )
            message = "2 deals flagged. CloudScale needs immediate attention."

        else:
            message = f"Task routed to {module.name}."
            details = f"Module: {module.name}\nPath: {module.path}"

        vault_path = None
        if intent == "save":
            vault_path = f"vault/decisions/{datetime.now(timezone.utc).strftime('%Y-%m-%d')}-task-save.md"

        return TaskResult(
            intent=intent,
            module=module.name,
            message=message,
            details=details,
            vault_path=vault_path,
        )

    def _real_execution(self, module: ModuleInfo, request: TaskRequest) -> TaskResult:
        """Placeholder for real module execution.

        Would shell out to the module's main entry point with
        appropriate arguments and capture output.
        """
        return TaskResult(
            intent="unknown",
            module=module.name,
            message="Real execution not yet wired.",
            details="Module path: " + module.path,
        )


# ———————————————————————————————————
# CLI entry point
# ———————————————————————————————————

def main():
    parser = argparse.ArgumentParser(description="Founder OS — Task Orchestrator")
    parser.add_argument("--demo", action="store_true", help="Run with mock execution")
    parser.add_argument("--message", type=str, default="find fintech Series A leads using HubSpot", help="Task description")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    orchestrator = TaskOrchestrator(demo_mode=args.demo)

    # Test with multiple sample intents
    sample_tasks = [
        args.message,
    ]

    if args.message == sample_tasks[0]:
        sample_tasks = [
            args.message,
            "research CloudScale for outbound",
            "score the Acme Corp deal",
            "generate cold email for fintech CEO",
            "save this insight: churn is driven by onboarding",
            "what deals are at risk this week?",
        ]

    results = []
    for task in sample_tasks:
        request = TaskRequest(
            raw_text=task,
            user_id="cli_user",
            source="cli",
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        result = orchestrator.execute(request)
        results.append(result)

        if not args.json:
            print(f"\n  Task: {task}")
            print(f"  Intent: {result.intent}")
            print(f"  Module: {result.module}")
            print(f"  {result.message}")
            if result.details:
                for line in result.details.split("\n")[:4]:
                    print(f"    {line}")

    if args.json:
        output = {
            "orchestrator": "Founder OS",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "results": [asdict(r) for r in results],
        }
        print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
