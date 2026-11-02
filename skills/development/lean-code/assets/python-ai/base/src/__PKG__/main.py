"""Composition root: builds adapters once at startup and wires them into the app."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from __PKG__.api import router
from __PKG__.config import get_settings
from __PKG__.llm import LLM, LLMClient


def create_app(llm: LLM | None = None) -> FastAPI:
    """Build the app. Pass `llm` to replace the real client (tests, local fakes)."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        client = llm
        if client is None:
            settings = get_settings()
            logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
            client = LLMClient(settings)
        app.state.llm = client
        yield
        await client.aclose()

    app = FastAPI(title="__NAME__", lifespan=lifespan)
    app.include_router(router)
    return app


app = create_app()


def run() -> None:
    """Console entry point: `uv run __NAME__`."""
    uvicorn.run("__PKG__.main:app", host="0.0.0.0", port=8000)  # noqa: S104
