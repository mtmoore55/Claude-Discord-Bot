from __future__ import annotations

import logging
import re

import discord
from discord.ext import commands

from bot.config import ALLOWED_CHANNEL_IDS, ALLOWED_ROLES
from bot.services.message_handler import stream_to_discord

log = logging.getLogger(__name__)


class Chat(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    def _is_mentioned(self, message: discord.Message) -> bool:
        return self.bot.user in message.mentions

    def _strip_mention(self, text: str) -> str:
        return re.sub(r"<@!?\d+>\s*", "", text).strip()

    def _is_bot_thread(self, thread: discord.Thread) -> bool:
        return thread.me is not None

    def _is_allowed(self, message: discord.Message) -> bool:
        """Check if the user/channel is allowed to use the bot."""
        # Check channel restriction
        if ALLOWED_CHANNEL_IDS:
            channel_id = (
                message.channel.parent_id
                if isinstance(message.channel, discord.Thread)
                else message.channel.id
            )
            if channel_id not in ALLOWED_CHANNEL_IDS:
                return False

        # Check role restriction
        if ALLOWED_ROLES and isinstance(message.author, discord.Member):
            user_roles = {role.name for role in message.author.roles}
            if not user_roles & ALLOWED_ROLES:
                return False

        return True

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        is_dm = isinstance(message.channel, discord.DMChannel)
        is_mention = self._is_mentioned(message)
        is_thread_reply = (
            isinstance(message.channel, discord.Thread)
            and self._is_bot_thread(message.channel)
        )

        if not (is_dm or is_mention or is_thread_reply):
            return

        if not is_dm and not self._is_allowed(message):
            return

        # Extract the prompt text
        if is_mention:
            prompt = self._strip_mention(message.content)
        else:
            prompt = message.content

        if not prompt:
            return

        # Determine where to respond
        if is_dm:
            channel = message.channel
        elif is_mention and not isinstance(message.channel, discord.Thread):
            thread_name = prompt[:100] if prompt else "Claude"
            channel = await message.create_thread(name=thread_name)
        else:
            channel = message.channel

        log.info(
            "Request from %s: %s",
            message.author.display_name,
            prompt[:100],
        )

        # Stream Claude Code's response
        async with channel.typing():
            text_stream = self.bot.claude.stream_response(prompt)
            reference = message if is_dm else None
            await stream_to_discord(channel, text_stream, reference=reference)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Chat(bot))
