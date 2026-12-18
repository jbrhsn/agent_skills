from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from __PKG__.main import create_app


class FakeLLM:
    """Deterministic stand-in for the real LLM client."""

    async def complete(self, prompt: str, *, system: str = "") -> str:
        return f"echo: {prompt}"

    async def aclose(self) -> None:
        return None


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app(llm=FakeLLM())) as test_client:
        yield test_client
