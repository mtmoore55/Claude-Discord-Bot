import logging

import discord
from discord.ext import commands

from bot.config import DISCORD_BOT_TOKEN
from bot.services.claude_client import ClaudeClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


class ClaudeBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True

        super().__init__(command_prefix="!", intents=intents)
        self.claude = ClaudeClient()

    async def setup_hook(self) -> None:
        await self.load_extension("bot.cogs.chat")
        log.info("Loaded chat cog")

    async def on_ready(self) -> None:
        log.info("Logged in as %s (id=%s)", self.user, self.user.id)
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.listening,
                name="@mentions",
            )
        )


def main() -> None:
    bot = ClaudeBot()
    bot.run(DISCORD_BOT_TOKEN)


if __name__ == "__main__":
    main()
