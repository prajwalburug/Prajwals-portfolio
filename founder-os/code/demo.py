"""
Founder OS — End-to-End Demo

Simulates the full loop:
  1. User sends a task (/task "find fintech leads")
  2. Intent classifier identifies the task type
  3. Orchestrator routes to the right module
  4. Module executes (mock for demo)
  5. Result logged to Obsidian vault (demo vault)
  6. Summary returned

Usage:
    python code/demo.py --demo
    python code/demo.py --demo --message "score Acme Corp deal"
    python code/demo.py --json
"""

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from task_orchestrator import TaskOrchestrator, TaskRequest
from memory_store import MemoryStore


def print_header(text: str):
    width = 66
    print(f"\n{'=' * width}")
    print(f"  {text}")
    print(f"{'=' * width}")


def main():
    parser = argparse.ArgumentParser(description="Founder OS — End-to-End Demo")
    parser.add_argument("--demo", action="store_true", help="Run demo mode")
    parser.add_argument("--message", type=str, help="Single task to process")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    print_header("Founder OS - End-to-End Demo")
    print(f"  Pipeline: Telegram -> Intent Classifier -> Orchestrator -> Module -> Vault")
    print(f"  Time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"  Mode: {'Demo (mock data)' if args.demo else 'Live'}")

    # Initialize components
    orchestrator = TaskOrchestrator(demo_mode=True)
    vault = MemoryStore(demo_mode=True)

    # Sample tasks spanning all intents
    sample_tasks = [
        args.message or "find fintech Series A leads using HubSpot",
        "research CloudScale for outbound",
        "score the Acme Corp deal",
        "generate cold email for fintech CEO",
        "save this insight: churn is driven by onboarding complexity",
        "what deals are at risk this week?",
    ]

    if args.message:
        sample_tasks = [args.message]

    results = []

    for i, task in enumerate(sample_tasks):
        print(f"\n  {'-' * 60}")
        print(f"  Step {i+1}: User messages: /task {task}")
        time.sleep(0.15)

        # 1. Classify + route
        request = TaskRequest(
            raw_text=task,
            user_id="demo_user",
            source="telegram_demo",
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

        result = orchestrator.execute(request)
        results.append(result)

        # 2. Log to vault
        vault_path = vault.write_task_result(
            f"Task: {task}\n"
            f"Intent: {result.intent}\n"
            f"Module: {result.module}\n"
            f"Result: {result.message}\n"
            + (f"Details:\n{result.details}\n" if result.details else ""),
            task_type=result.intent,
        )

        print(f"  {result.intent:>10s} -> {result.module}")
        print(f"  -> {result.message}")
        if result.details:
            detail_preview = result.details[:120].replace("\n", " | ")
            print(f"  -> {detail_preview}...")
        print(f"  -> Vault: .../{Path(vault_path).relative_to(vault.vault_path)}")

    # Summary
    print(f"\n  {'-' * 60}")
    print_header("Session Summary")
    intent_counts = {}
    for r in results:
        intent_counts[r.intent] = intent_counts.get(r.intent, 0) + 1

    print(f"\n  Tasks processed: {len(results)}")
    print(f"  Intents:")
    for intent, count in sorted(intent_counts.items()):
        print(f"    {intent:>10s}: {count}")
    print(f"  Modules used: {len(set(r.module for r in results))}")
    print(f"  Vault entries: {len(results)}")

    # Show vault contents
    print(f"\n  Vault folders populated:")
    for folder in ["playbooks", "leads", "meetings", "tasks"]:
        notes = vault.list_recent_notes(folder, limit=3)
        if notes:
            print(f"    {folder}/ ({len(notes)} files):")
            for n in notes:
                print(f"      {n['name']}")

    if args.json:
        output = {
            "founder_os": {
                "version": "1.0.0",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "tasks": [asdict(r) for r in results],
                "vault_location": str(vault.vault_path),
            }
        }
        print(f"\n  JSON:\n{json.dumps(output, indent=2)[:3000]}")

    print()
    return results


if __name__ == "__main__":
    main()
