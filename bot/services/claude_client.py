from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import AsyncIterator

from bot.config import CLAUDE_MODEL, REPO_PATH

log = logging.getLogger(__name__)


class ClaudeClient:
    """Runs Claude Code CLI as a subprocess, streaming output back."""

    def __init__(self) -> None:
        self.repo_path = REPO_PATH
        self.model = CLAUDE_MODEL

    async def stream_response(self, prompt: str) -> AsyncIterator[str]:
        """Spawn `claude -p` and yield text chunks as they arrive."""
        cmd = [
            "claude",
            "--print",
            "--output-format", "stream-json",
            "--model", self.model,
            "--permission-mode", "auto",
            "--no-chrome",
            prompt,
        ]

        log.info("Spawning claude CLI in %s", self.repo_path)

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=self.repo_path,
            )
        except FileNotFoundError:
            yield "*Error: `claude` CLI not found. Make sure Claude Code is installed and on your PATH.*"
            return

        try:
            async for line in process.stdout:
                decoded = line.decode("utf-8", errors="replace").strip()
                if not decoded:
                    continue

                try:
                    event = json.loads(decoded)
                except json.JSONDecodeError:
                    # Plain text fallback (shouldn't happen with stream-json)
                    yield decoded
                    continue

                event_type = event.get("type")

                if event_type == "assistant" and "message" in event:
                    # Extract text from content blocks
                    for block in event["message"].get("content", []):
                        if block.get("type") == "text":
                            yield block["text"]

                elif event_type == "content_block_delta":
                    delta = event.get("delta", {})
                    if delta.get("type") == "text_delta":
                        yield delta.get("text", "")

                elif event_type == "result":
                    # Final result — extract text if we haven't already
                    result_text = event.get("result", "")
                    if result_text:
                        yield result_text

            await process.wait()

            if process.returncode and process.returncode != 0:
                stderr = await process.stderr.read()
                err_msg = stderr.decode("utf-8", errors="replace").strip()
                if err_msg:
                    log.error("Claude CLI stderr: %s", err_msg)
                    yield f"\n\n*Claude Code exited with an error: {err_msg[:500]}*"

        except Exception:
            log.exception("Error reading claude CLI output")
            yield "\n\n*An error occurred while running Claude Code.*"
            process.kill()
            await process.wait()
