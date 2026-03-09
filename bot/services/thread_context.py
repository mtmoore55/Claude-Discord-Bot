from __future__ import annotations

import base64
import logging

import aiohttp
import discord

from bot.config import MAX_THREAD_MESSAGES

log = logging.getLogger(__name__)

IMAGE_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}


async def _download_image(url: str) -> tuple[str, str] | None:
    """Download an image and return (base64_data, media_type) or None."""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return None
                content_type = resp.content_type or ""
                if content_type not in IMAGE_TYPES:
                    return None
                data = await resp.read()
                return base64.standard_b64encode(data).decode(), content_type
    except Exception:
        log.exception("Failed to download image: %s", url)
        return None


def _build_content_blocks(
    text: str, images: list[tuple[str, str]]
) -> list[dict] | str:
    """Build Claude content blocks. Returns plain string if no images."""
    if not images:
        return text

    blocks: list[dict] = []
    for b64, media_type in images:
        blocks.append(
            {
                "type": "image",
                "source": {"type": "base64", "media_type": media_type, "data": b64},
            }
        )
    if text:
        blocks.append({"type": "text", "text": text})
    return blocks


async def build_messages(
    thread: discord.Thread | discord.DMChannel,
    bot_id: int,
    current_message: discord.Message,
) -> list[dict]:
    """Fetch thread/DM history and convert to Claude message format.

    For threads: fetches up to MAX_THREAD_MESSAGES from history.
    For DMs: fetches recent history.
    The current message is always included at the end.
    """
    history_messages: list[discord.Message] = []

    if isinstance(thread, discord.Thread):
        async for msg in thread.history(limit=MAX_THREAD_MESSAGES, oldest_first=True):
            if msg.id != current_message.id:
                history_messages.append(msg)
    elif isinstance(thread, discord.DMChannel):
        msgs = []
        async for msg in thread.history(limit=MAX_THREAD_MESSAGES):
            if msg.id != current_message.id:
                msgs.append(msg)
        history_messages = list(reversed(msgs))

    history_messages.append(current_message)

    claude_messages: list[dict] = []

    for msg in history_messages:
        if msg.author.bot and msg.author.id == bot_id:
            role = "assistant"
            text = msg.content
        else:
            role = "user"
            display = msg.author.display_name
            text = f"**@{display}**: {msg.content}" if msg.content else f"**@{display}**:"

        # Collect image attachments
        images: list[tuple[str, str]] = []
        for attachment in msg.attachments:
            if attachment.content_type and attachment.content_type in IMAGE_TYPES:
                result = await _download_image(attachment.url)
                if result:
                    images.append(result)

        content = _build_content_blocks(text, images) if role == "user" else text

        # Merge consecutive same-role messages
        if claude_messages and claude_messages[-1]["role"] == role:
            prev = claude_messages[-1]["content"]
            if isinstance(prev, str) and isinstance(content, str):
                claude_messages[-1]["content"] = prev + "\n" + content
            elif isinstance(prev, str) and isinstance(content, list):
                claude_messages[-1]["content"] = [{"type": "text", "text": prev}] + content
            elif isinstance(prev, list) and isinstance(content, str):
                prev.append({"type": "text", "text": content})
            elif isinstance(prev, list) and isinstance(content, list):
                prev.extend(content)
        else:
            claude_messages.append({"role": role, "content": content})

    # Claude requires messages to start with "user"
    if claude_messages and claude_messages[0]["role"] == "assistant":
        claude_messages.insert(0, {"role": "user", "content": "[start of conversation]"})

    return claude_messages
