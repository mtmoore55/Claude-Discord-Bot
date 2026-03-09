import os

from dotenv import load_dotenv

load_dotenv()

DISCORD_BOT_TOKEN = os.environ["DISCORD_BOT_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
MAX_THREAD_MESSAGES = int(os.getenv("MAX_THREAD_MESSAGES", "50"))

SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are Claude, an AI assistant by Anthropic, chatting in a Discord server. "
    "Be helpful, concise, and friendly. Use Discord-compatible markdown for formatting. "
    "When multiple users are in a thread, pay attention to who is speaking — usernames "
    "are shown as **@username** before each message.",
)
