"""LLM adapter: the only module that imports the provider SDK."""

from typing import Protocol

from anthropic import AsyncAnthropic, omit

from __PKG__.config import Settings


class LLM(Protocol):
    async def complete(self, prompt: str, *, system: str = "") -> str: ...
    async def aclose(self) -> None: ...


class LLMClient:
    """Anthropic-backed LLM. Built once at startup and shared across requests."""

    def __init__(self, settings: Settings) -> None:
        self._client = AsyncAnthropic(api_key=settings.llm_api_key.get_secret_value(), max_retries=3, timeout=60)
        self._model = settings.llm_model
        self._max_tokens = settings.llm_max_tokens

    async def complete(self, prompt: str, *, system: str = "") -> str:
        message = await self._client.messages.create(
            model=self._model,
            max_tokens=self._max_tokens,
            system=system or omit,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in message.content if block.type == "text")

    async def aclose(self) -> None:
        await self._client.close()
