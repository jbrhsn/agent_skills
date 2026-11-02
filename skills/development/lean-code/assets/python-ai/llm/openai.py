"""LLM adapter: the only module that imports the provider SDK."""

from typing import Protocol

from openai import AsyncOpenAI, omit

from __PKG__.config import Settings


class LLM(Protocol):
    async def complete(self, prompt: str, *, system: str = "") -> str: ...
    async def aclose(self) -> None: ...


class LLMClient:
    """OpenAI-backed LLM (Responses API). Built once at startup and shared across requests."""

    def __init__(self, settings: Settings) -> None:
        self._client = AsyncOpenAI(api_key=settings.llm_api_key.get_secret_value(), max_retries=3, timeout=60)
        self._model = settings.llm_model
        self._max_tokens = settings.llm_max_tokens

    async def complete(self, prompt: str, *, system: str = "") -> str:
        response = await self._client.responses.create(
            model=self._model,
            input=prompt,
            instructions=system or omit,
            max_output_tokens=self._max_tokens,
        )
        return response.output_text

    async def aclose(self) -> None:
        await self._client.close()
