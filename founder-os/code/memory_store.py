"""
Founder OS — Obsidian Vault Memory Store

Reads from and writes to the Obsidian vault. Provides:
  - Context window: pull relevant notes for a task
  - Task logging: write results back to vault
  - Note queries: find notes by tag, folder, title match

In —demo mode, uses a temp directory. In —real mode, uses the
user's actual vault path from environment or argument.

Usage:
    python code/memory_store.py —demo
    python code/memory_store.py —demo —task "find fintech leads"
    python code/memory_store.py —real —vault C:/Users/me/vault
"""

import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


class MemoryStore:
    """Interface to the Obsidian vault."""

    def __init__(self, vault_path: Optional[str] = None, demo_mode: bool = False):
        self.demo_mode = demo_mode

        if demo_mode:
            self.vault_path = Path(__file__).resolve().parent / "_demo_vault"
            self.vault_path.mkdir(exist_ok=True)
            self._seed_demo_vault()
        else:
            vault = vault_path or os.environ.get("OBSIDIAN_VAULT_PATH", "")
            if not vault:
                print("[!] No vault path set. Use —vault or $OBSIDIAN_VAULT_PATH")
                sys.exit(1)
            self.vault_path = Path(vault)

        self._ensure_folders()

    def _seed_demo_vault(self):
        """Create sample vault structure for demo."""
        folders = ["decisions", "meetings", "leads", "playbooks", "daily", "tasks"]
        for f in folders:
            (self.vault_path / f).mkdir(exist_ok=True)

        samples = {
            "playbooks/icp-criteria.md": """# ICP Criteria

## Target Industries
- Fintech, SaaS, MarTech, HealthTech

## Company Size
- 50-500 employees (sweet spot)
- $5M-$50M revenue

## Decision Maker Roles
- CTO, VP Engineering, Head of Product
- CEO/Founder (seed/Series A)
- VP Sales (mid-market)
""",
            "playbooks/scoring-rules.md": """# Lead Scoring Rules

## Dimensions
- ICP Fit: 40% (industry × size × role)
- Intent Signal: 25% (page visited, content downloaded)
- Engagement: 20% (email opens/clicks, visit count)
- Enrichment: 15% (funding, tech stack, hiring)

## Thresholds
- 80+ : Route to closer pipeline
- 60-79 : Route to setter pipeline
- 40-59 : Route to nurture
- < 40 : No action
""",
            "meetings/2026-06-20-internal-standup.md": """# Standup — June 20

## Wins
- Closed Acme Corp deal ($45k ACV)
- 3 new outbound leads from tech adoption signal

## Blockers
- HubSpot API rate limiting on enrichment
- Need competitive intel for RFP due Friday

## Today
- Demo prep for CloudScale
- Follow up with DataBridge
""",
            "leads/acme-corp.md": """# Acme Corp

## Status: Customer
- Founded: 2019
- Employees: 120
- Industry: Fintech
- Funding: $15M Series A
- Tech Stack: HubSpot, Intercom, Stripe, Snowflake

## Contacts
- Sarah Miller (CTO) — champion
- James Cooper (VP Eng) — economic buyer

## Notes
- Won after competitive evaluation against CompetitorX
- Key differentiator: AI scoring engine, not just rules
""",
        }

        for path, content in samples.items():
            file = self.vault_path / path
            file.write_text(content, encoding="utf-8")

    def _ensure_folders(self):
        """Create standard vault folders if missing."""
        for folder in ["tasks", "decisions", "meetings", "leads", "playbooks", "daily"]:
            (self.vault_path / folder).mkdir(exist_ok=True)

    def get_context(self, task_type: str = "") -> str:
        """Build a context window from relevant vault notes.

        Args:
            task_type: Optional filter — "research", "score", "content", "save"

        Returns:
            Concatenated relevant note content, truncated to 8000 chars.
        """
        parts = []

        # Always include playbooks
        playbook_dir = self.vault_path / "playbooks"
        if playbook_dir.exists():
            for f in sorted(playbook_dir.iterdir()):
                if f.suffix == ".md":
                    parts.append(f"--- {f.stem} ---\n{f.read_text(encoding='utf-8')[:2000]}")

        # Task-specific
        if task_type == "research":
            lead_dir = self.vault_path / "leads"
            if lead_dir.exists():
                for f in sorted(lead_dir.iterdir())[:3]:
                    if f.suffix == ".md":
                        parts.append(f.read_text(encoding='utf-8')[:1500])

        elif task_type == "score":
            meeting_dir = self.vault_path / "meetings"
            if meeting_dir.exists():
                for f in sorted(meeting_dir.iterdir())[-3:]:
                    if f.suffix == ".md":
                        parts.append(f.read_text(encoding='utf-8')[:1500])

        context = "\n\n".join(parts)
        if len(context) > 8000:
            context = context[:8000] + "\n\n[...truncated]"

        return context

    def write_task_result(self, content: str, task_type: str = "") -> str:
        """Write a task result to the vault. Returns the file path."""
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        folder_map = {
            "research": "leads",
            "score": "meetings",
            "content": "daily",
            "save": "decisions",
        }
        folder = folder_map.get(task_type, "tasks")
        filename = f"{date_str}-task-{task_type or 'general'}.md"

        path = self.vault_path / folder / filename
        # Append if file exists
        mode = "a" if path.exists() else "w"
        with open(path, mode, encoding="utf-8") as f:
            if mode == "w":
                f.write(f"# Task Log — {date_str}\n\n")
            f.write(content + "\n\n---\n")

        return str(path)

    def list_recent_notes(self, folder: str = "tasks", limit: int = 5) -> list[dict]:
        """List recent notes in a vault folder."""
        folder_path = self.vault_path / folder
        if not folder_path.exists():
            return []

        notes = []
        for f in sorted(folder_path.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if f.suffix == ".md":
                notes.append({
                    "name": f.stem,
                    "path": str(f),
                    "modified": datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc).isoformat(),
                    "size": f.stat().st_size,
                })
            if len(notes) >= limit:
                break
        return notes

    def find_notes(self, query: str, folder: str = "") -> list[dict]:
        """Find notes by title or content match."""
        search_dir = self.vault_path
        if folder:
            search_dir = search_dir / folder
            if not search_dir.exists():
                return []

        results = []
        for f in search_dir.rglob("*.md"):
            if query.lower() in f.stem.lower():
                results.append({
                    "name": f.stem,
                    "path": str(f),
                    "match": f"title: {f.stem}",
                })
            else:
                content = f.read_text(encoding="utf-8")[:500]
                if query.lower() in content.lower():
                    # Find first line with match
                    for line in content.split("\n"):
                        if query.lower() in line.lower():
                            results.append({
                                "name": f.stem,
                                "path": str(f),
                                "match": line.strip()[:120],
                            })
                            break

        return results[:10]


def main():
    parser = argparse.ArgumentParser(description="Founder OS — Memory Store (Obsidian Vault)")
    parser.add_argument("--demo", action="store_true", help="Use demo vault")
    parser.add_argument("--real", action="store_true", help="Use real vault path")
    parser.add_argument("--vault", type=str, help="Path to Obsidian vault (real mode)")
    parser.add_argument("--query", type=str, help="Search vault for notes")
    parser.add_argument("--task", type=str, help="Simulate a task + write result")
    parser.add_argument("--context", type=str, help="Get context for a task type")
    parser.add_argument("--list", type=str, nargs="?", const="tasks", help="List recent notes in folder")
    args = parser.parse_args()

    store = MemoryStore(vault_path=args.vault, demo_mode=args.demo or not args.real)

    if args.query:
        results = store.find_notes(args.query)
        print(f"\n  Found {len(results)} notes matching '{args.query}':")
        for r in results:
            print(f"    [{r['name']}] {r['match']}")
        return

    if args.list:
        notes = store.list_recent_notes(args.list)
        print(f"\n  Recent notes in '{args.list}/':")
        for n in notes:
            print(f"    {n['name']}  ({n['modified'][:10]})  {n['size']}b")
        return

    if args.context:
        context = store.get_context(args.context)
        print(f"\n  Context window for '{args.context}':")
        print(f"  ({len(context)} chars)")
        print(context[:1000])
        return

    if args.task:
        result_path = store.write_task_result(
            f"Task: {args.task}\nResult: Simulated execution completed.\nScore: 85/100\nAssigned: Closer pipeline",
            task_type="research" if "find" in args.task.lower() else "save",
        )
        print(f"\n  Task result written to: {result_path}")
        return

    print("\n  Memory Store — Demo Vault:")
    store._seed_demo_vault()
    notes = store.list_recent_notes("playbooks")
    print(f"  Playbooks ({len(notes)}):")
    for n in notes:
        print(f"    {n['name']}")
    notes = store.list_recent_notes("leads")
    print(f"  Leads ({len(notes)}):")
    for n in notes:
        print(f"    {n['name']}")
    print(f"\n  Context for 'research':")
    ctx = store.get_context("research")
    print(f"  ({len(ctx)} chars)")


if __name__ == "__main__":
    main()
