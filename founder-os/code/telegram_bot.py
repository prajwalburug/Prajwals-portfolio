"""
Founder OS — Telegram Bot Interface

Connects Telegram (BotFather-created bot) to the task orchestrator.
Two modes:
  —demo  : Simulates bot interaction locally, no real Telegram required
  —real  : Connects to actual Telegram Bot API (requires —token)

Setup (real mode):
  1. Open Telegram, search @BotFather
  2. Send /newbot, choose a name (e.g. "Founder OS Bot")
  3. BotFather sends you an API token
  4. Run: python telegram_bot.py —real —token YOUR_TOKEN

Usage:
    python code/telegram_bot.py —demo
    python code/telegram_bot.py —demo —message "find fintech leads"
    python code/telegram_bot.py —real —token 123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
"""

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Add parent to path for module imports
sys.path.insert(0, str(Path(__file__).resolve().parent))
from task_orchestrator import TaskOrchestrator, TaskRequest, TaskResult

# ———————————————————————————————————
# Mock Telegram simulation
# ———————————————————————————————————

MOCK_USER = {
    "id": 1001,
    "first_name": "Prajwal",
    "username": "founder_os_user",
}

SAMPLE_MESSAGES = [
    "/task find fintech companies using HubSpot, Series A+",
    "/task what deals are at risk this week?",
    "/task save this insight: customer churn is driven by onboarding",
    "/task generate cold email for a Series A fintech CEO",
    "/help",
]


class MockTelegramBot:
    """Simulates a Telegram bot session for —demo mode."""

    def __init__(self, message: Optional[str] = None):
        self.user = MOCK_USER
        self.orchestrator = TaskOrchestrator(demo_mode=True)
        self.custom_message = message

    def run(self):
        print(f"\n  Founder OS — Telegram Bot (DEMO MODE)")
        print(f"  User: {self.user['first_name']} (@{self.user['username']})")
        print(f"  {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
        print(f"\n  Type: /task <description>  or  /help  or  quit")
        print(f"  " + "-" * 50)

        if self.custom_message:
            messages = [self.custom_message]
        else:
            messages = SAMPLE_MESSAGES

        for msg in messages:
            self._process_message(msg)
            time.sleep(0.3)

        # Interactive mode if no custom message and not in batch
        if not self.custom_message:
            try:
                while True:
                    msg = input("\n  > ").strip()
                    if msg.lower() in ("quit", "exit", "q"):
                        print("  Goodbye.")
                        break
                    self._process_message(msg)
            except (EOFError, KeyboardInterrupt):
                print("\n  Goodbye.")

    def _process_message(self, text: str):
        print(f"\n  [{self.user['first_name']}] {text}")

        if text.startswith("/help"):
            print(self._help_text())
            return

        if not text.startswith("/task"):
            print("  [bot] Send /task <description> to create a task.")
            print(f"  [bot] Or send /help for available commands.")
            return

        task_desc = text.replace("/task", "", 1).strip()
        if not task_desc:
            print("  [bot] Please describe your task.")
            return

        request = TaskRequest(
            raw_text=task_desc,
            user_id=str(self.user["id"]),
            source="telegram_demo",
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

        result = self.orchestrator.execute(request)
        print(f"  [bot] Intent: {result.intent}")
        print(f"  [bot] Module: {result.module}")
        print(f"  [bot] {result.message}")

        if result.details:
            print(f"  [bot] Details:")
            for line in result.details.split("\n")[:5]:
                print(f"         {line}")

        if result.vault_path:
            print(f"  [bot] Logged to vault: {result.vault_path}")

    def _help_text(self):
        return """  [bot] Founder OS — Available Commands:
    /task research <company>    — Run account research
    /task find <criteria>       — Find leads matching criteria
    /task score <company>       — Score a deal or lead
    /task generate <type>       — Generate email, sequences
    /task save <insight>        — Save to memory vault
    /task what's at risk?       — Deal risk check
    /help                       — Show this message"""


# ———————————————————————————————————
# Real Telegram bot (uses python-telegram-bot)
# ———————————————————————————————————

class RealTelegramBot:
    """Connects to Telegram via BotFather token.

    Requires: pip install python-telegram-bot

    Falls back to mock mode if library not installed.
    """

    def __init__(self, token: str):
        self.token = token
        self.orchestrator = TaskOrchestrator(demo_mode=False)

    def run(self):
        try:
            from telegram import Update
            from telegram.ext import Application, CommandHandler, MessageHandler, filters
        except ImportError:
            print("[!] python-telegram-bot not installed.")
            print("    Install: pip install python-telegram-bot")
            print("    Falling back to mock mode.")
            MockTelegramBot().run()
            return

        async def handle_message(update: Update, context):
            if not update.message or not update.message.text:
                return

            text = update.message.text.strip()
            user = update.effective_user
            user_tag = f"{user.first_name} (@{user.username})" if user else "unknown"

            print(f"  [{user_tag}] {text}")

            if text.startswith("/start"):
                await update.message.reply_text(
                    "Welcome to Founder OS.\n"
                    "Send /task <description> to create a task.\n"
                    "Send /help for available commands."
                )
                return

            if text.startswith("/help"):
                await update.message.reply_text(
                    "Available commands:\n"
                    "/task research <company>\n"
                    "/task find <criteria>\n"
                    "/task score <company>\n"
                    "/task generate <type>\n"
                    "/task save <insight>\n"
                    "/task what's at risk?\n"
                    "/help"
                )
                return

            if not text.startswith("/task"):
                await update.message.reply_text("Send /task <description> to get started. Or /help.")
                return

            task_desc = text.replace("/task", "", 1).strip()
            if not task_desc:
                await update.message.reply_text("Please describe your task.")
                return

            request = TaskRequest(
                raw_text=task_desc,
                user_id=str(update.effective_user.id),
                source="telegram",
                timestamp=datetime.now(timezone.utc).isoformat(),
            )

            result = self.orchestrator.execute(request)
            response = f"[{result.intent}] {result.message}"

            if result.details:
                detail_lines = result.details.split("\n")[:3]
                response += "\n\n" + "\n".join(detail_lines)

            await update.message.reply_text(response)

        app = Application.builder().token(self.token).build()
        app.add_handler(CommandHandler("start", handle_message))
        app.add_handler(CommandHandler("help", handle_message))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

        print("  Founder OS — Telegram Bot (LIVE MODE)")
        print(f"  Bot: @{app.bot.username}")
        print("  Press Ctrl+C to stop.")
        app.run_polling()


# ———————————————————————————————————
# Entry point
# ———————————————————————————————————

def main():
    parser = argparse.ArgumentParser(description="Founder OS — Telegram Bot")
    parser.add_argument("--demo", action="store_true", help="Run in mock mode (no Telegram)")
    parser.add_argument("--real", action="store_true", help="Run in live mode (requires —token)")
    parser.add_argument("--token", type=str, help="BotFather API token (for —real mode)")
    parser.add_argument("--message", type=str, help="Single message to process (demo mode)")
    args = parser.parse_args()

    if args.demo or not args.real:
        MockTelegramBot(message=args.message).run()
    elif args.real:
        if not args.token:
            print("[!] —real mode requires —token <BOT_TOKEN>")
            print("    Create a bot via @BotFather in Telegram to get a token.")
            sys.exit(1)
        RealTelegramBot(token=args.token).run()


if __name__ == "__main__":
    main()
