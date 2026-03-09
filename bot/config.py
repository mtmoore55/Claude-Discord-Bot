import os

from dotenv import load_dotenv

load_dotenv()

DISCORD_BOT_TOKEN = os.environ["DISCORD_BOT_TOKEN"]

# Path to the repo Claude Code will work in
REPO_PATH = os.getenv("REPO_PATH", os.path.expanduser("~/Code/Swolemates"))

# Optional: restrict bot to specific channel IDs (comma-separated)
# If empty, bot responds in any channel where it's mentioned
_allowed = os.getenv("ALLOWED_CHANNEL_IDS", "")
ALLOWED_CHANNEL_IDS: set[int] = {int(c) for c in _allowed.split(",") if c.strip()}

# Optional: restrict to specific Discord role names
_roles = os.getenv("ALLOWED_ROLES", "")
ALLOWED_ROLES: set[str] = {r.strip() for r in _roles.split(",") if r.strip()}

# Claude Code CLI settings
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "sonnet")
