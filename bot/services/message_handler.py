from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import AsyncIterator

import discord

log = logging.getLogger(__name__)

DISCORD_MAX_LENGTH = 2000
SAFE_LENGTH = 1900  # Leave room for markdown closing
EDIT_INTERVAL = 1.0  # Seconds between Discord message edits


def _find_split_point(text: str, limit: int) -> int:
    """Find a good split point in text, respecting markdown boundaries."""
    if len(text) <= limit:
        return len(text)

    # Try to split at a double newline (paragraph break)
    idx = text.rfind("\n\n", 0, limit)
    if idx > limit // 2:
        return idx

    # Try single newline
    idx = text.rfind("\n", 0, limit)
    if idx > limit // 2:
        return idx

    # Try space
    idx = text.rfind(" ", 0, limit)
    if idx > limit // 2:
        return idx

    # Hard split as last resort
    return limit


def _count_open_code_fences(text: str) -> bool:
    """Check if there's an unclosed code fence in the text."""
    count = 0
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("```"):
            count += 1
    return count % 2 == 1


async def stream_to_discord(
    channel: discord.abc.Messageable,
    text_stream: AsyncIterator[str],
    *,
    reference: discord.Message | None = None,
) -> None:
    """Stream Claude's response to Discord, handling message length limits.

    Sends an initial message and edits it as chunks arrive. When the message
    approaches Discord's 2000 char limit, finalizes it and starts a new one.
    """
    buffer = ""
    current_msg: discord.Message | None = None
    last_edit = 0.0

    async def _send_or_edit(text: str, final: bool = False) -> None:
        nonlocal current_msg, last_edit
        now = time.monotonic()

        if not text.strip():
            return

        if current_msg is None:
            current_msg = await channel.send(
                text,
                reference=reference,
                mention_author=False,
            )
            last_edit = now
        elif final or (now - last_edit >= EDIT_INTERVAL):
            try:
                await current_msg.edit(content=text)
                last_edit = now
            except discord.HTTPException:
                log.exception("Failed to edit message")

    async def _finalize_and_start_new(text_so_far: str) -> str:
        """Split text, finalize current message, start fresh."""
        nonlocal current_msg

        split_at = _find_split_point(text_so_far, SAFE_LENGTH)
        finalized = text_so_far[:split_at]

        # Close any open code fences in the finalized chunk
        if _count_open_code_fences(finalized):
            finalized += "\n```"

        await _send_or_edit(finalized, final=True)
        current_msg = None

        remainder = text_so_far[split_at:].lstrip("\n")

        # Re-open code fence in remainder if we closed one
        if _count_open_code_fences(text_so_far[:split_at]):
            remainder = "```\n" + remainder

        return remainder

    try:
        async for chunk in text_stream:
            buffer += chunk

            if len(buffer) >= SAFE_LENGTH:
                buffer = await _finalize_and_start_new(buffer)
            else:
                await _send_or_edit(buffer)

        # Final edit with complete text
        if buffer.strip():
            if len(buffer) >= SAFE_LENGTH:
                buffer = await _finalize_and_start_new(buffer)
            if buffer.strip():
                await _send_or_edit(buffer, final=True)

    except Exception:
        log.exception("Error streaming response to Discord")
        error_text = buffer + "\n\n*An error occurred while streaming the response.*"
        await _send_or_edit(error_text[:DISCORD_MAX_LENGTH], final=True)
