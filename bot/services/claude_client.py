from __future__ import annotations

import logging
from collections.abc import AsyncIterator

import anthropic

from bot.config import ANTHROPIC_API_KEY, CLAUDE_MODEL, SYSTEM_PROMPT

log = logging.getLogger(__name__)


class ClaudeClient:
    def __init__(self) -> None:
        self.client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_API_KEY)
        self.model = CLAUDE_MODEL

    async def stream_response(
        self,
        messages: list[dict],
        system: str | None = None,
    ) -> AsyncIterator[str]:
        """Stream text deltas from Claude. Yields partial text chunks."""
        try:
            async with self.client.messages.stream(
                model=self.model,
                max_tokens=4096,
                system=system or SYSTEM_PROMPT,
                messages=messages,
                tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}],
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except anthropic.APIStatusError as exc:
            log.error("Anthropic API error: %s", exc)
            yield f"\n\n*Claude encountered an API error ({exc.status_code}). Please try again later.*"
        except anthropic.APIConnectionError:
            log.error("Could not connect to Anthropic API")
            yield "\n\n*Could not connect to the Claude API. Please try again later.*"
