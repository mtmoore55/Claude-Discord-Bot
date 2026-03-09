from __future__ import annotations

import logging
import re

import discord
from discord.ext import commands

from bot.services.message_handler import stream_to_discord
from bot.services.thread_context import build_messages

log = logging.getLogger(__name__)


class Chat(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    def _is_mentioned(self, message: discord.Message) -> bool:
        """Check if the bot was @mentioned in the message."""
        return self.bot.user in message.mentions

    def _strip_mention(self, text: str) -> str:
        """Remove the bot's @mention from the message text."""
        return re.sub(r"<@!?\d+>\s*", "", text).strip()

    def _is_bot_thread(self, thread: discord.Thread) -> bool:
        """Check if the bot is a participant in this thread."""
        return thread.me is not None

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        # Ignore messages from bots (including self)
        if message.author.bot:
            return

        is_dm = isinstance(message.channel, discord.DMChannel)
        is_mention = self._is_mentioned(message)
        is_thread_reply = (
            isinstance(message.channel, discord.Thread) and self._is_bot_thread(message.channel)
        )

        if not (is_dm or is_mention or is_thread_reply):
            return

        # Determine the channel to respond in
        if is_dm:
            channel = message.channel
            text = message.content
        elif is_mention and not isinstance(message.channel, discord.Thread):
            # Create or use a thread for channel mentions
            text = self._strip_mention(message.content)
            thread_name = text[:100] if text else "Claude"
            channel = await message.create_thread(name=thread_name)
        elif is_mention and isinstance(message.channel, discord.Thread):
            channel = message.channel
            text = self._strip_mention(message.content)
        else:
            # Thread reply
            channel = message.channel
            text = message.content

        if not text and not message.attachments:
            return

        log.info(
            "Responding to %s in %s",
            message.author.display_name,
            getattr(channel, "name", "DM"),
        )

        # Build conversation context
        try:
            claude_messages = await build_messages(channel, self.bot.user.id, message)
        except Exception:
            log.exception("Failed to build thread context")
            await channel.send("Sorry, I had trouble reading the conversation history.")
            return

        # Stream response
        async with channel.typing():
            text_stream = self.bot.claude.stream_response(claude_messages)
            reference = message if is_dm else None
            await stream_to_discord(channel, text_stream, reference=reference)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Chat(bot))
