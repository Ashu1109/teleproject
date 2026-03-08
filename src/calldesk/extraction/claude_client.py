from __future__ import annotations

import logging

from openai import AsyncOpenAI

from calldesk.extraction.prompts import SYSTEM_PROMPT, build_user_prompt
from calldesk.retry.backoff import async_retry_with_backoff

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Claude task extraction client via OpenRouter (OpenAI-compatible API)."""

    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str = "anthropic/claude-sonnet-4",
    ) -> None:
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self._model = model

    @async_retry_with_backoff(max_retries=3, base_delay=2.0)
    async def extract_tasks(
        self,
        transcript: str,
        roster_names: tuple[str, ...] = (),
        sender_name: str = "Unknown",
    ) -> str:
        """Send transcript to Claude and return raw response text with extracted tasks."""
        logger.info("Extracting tasks from transcript (%d chars)", len(transcript))

        user_prompt = build_user_prompt(transcript, roster_names, sender_name)

        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
            max_tokens=4096,
        )

        content = response.choices[0].message.content or ""
        logger.info("Task extraction complete: %d chars response", len(content))
        return content
