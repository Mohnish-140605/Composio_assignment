"""
llm_client.py — Centralized LLM wrapper using Groq (free Llama models).

Keep all LLM calls in one file so the rest of the pipeline is easy to test and
swap between OpenAI, Groq, Gemini, Claude, or a local model later.

WHY GROQ: Groq offers free-tier access to Llama 3 models with extremely fast
inference. This avoids the OpenAI quota issue and keeps the project cost-free.

RATE LIMIT STRATEGY:
- Use llama-3.1-8b-instant (lowest token usage per call on Groq)
- Add a sleep delay between calls to avoid per-minute TPM limits
- Retry once with backoff on 429 errors before giving up
"""

### IMPORTS ###
from __future__ import annotations

import json
import os
import time
from typing import Any, Optional, Type, TypeVar

from pydantic import BaseModel
from groq import Groq

T = TypeVar("T", bound=BaseModel)


### EXCEPTIONS ###

class LLMNotConfiguredError(RuntimeError):
    """Raised when no API key is available for the LLM provider."""
    pass


### CORE CLIENT ###

class LLMClient:
    """
    A thin wrapper around the Groq SDK.
    All agent modules (extraction, validation, pattern analysis) call this
    instead of directly importing groq. This makes swapping providers trivial.
    """

    def __init__(self) -> None:
        self.api_key = os.getenv("GROQ_API_KEY", "")
        # llama-3.1-8b-instant: much lower token cost per call than 70b
        # This is crucial for staying within the free-tier daily token limit
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self._client: Optional[Groq] = None

        if self.api_key:
            self._client = Groq(api_key=self.api_key)

    @property
    def is_configured(self) -> bool:
        return self._client is not None

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: Optional[Type[T]] = None
    ) -> Any:
        """
        Send a chat completion request and return parsed JSON.
        Retries once after a 15-second pause on rate limit errors (429).
        """
        if not self._client:
            raise LLMNotConfiguredError(
                "GROQ_API_KEY is missing. Get a free key at https://console.groq.com and add it to .env"
            )

        if schema:
            system_prompt += f"\n\nYou MUST return a JSON object exactly matching this schema: {schema.model_json_schema()}"

        ### STEP: Try with one retry on rate limit ###
        for attempt in range(2):
            try:
                response = self._client.chat.completions.create(
                    model=self.model,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.1,
                    max_tokens=1024,  # Cap response tokens to conserve daily quota
                )
                content = response.choices[0].message.content or "{}"
                data = json.loads(content)

                if schema:
                    return schema.model_validate(data)
                return data

            except Exception as e:
                err_str = str(e)
                if "429" in err_str and attempt == 0:
                    # Rate limited — wait 15 seconds and retry once
                    print(f"  [Rate limit hit, waiting 15s before retry...]")
                    time.sleep(15)
                    continue
                raise  # Re-raise on second attempt or non-429 errors
