"""HTTP routes. Handlers stay thin: validate, call, return."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from __PKG__.llm import LLM

SYSTEM_PROMPT = "You are a helpful, concise assistant."

router = APIRouter()


def get_llm(request: Request) -> LLM:
    return request.app.state.llm


LLMDep = Annotated[LLM, Depends(get_llm)]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class ChatResponse(BaseModel):
    reply: str


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/chat")
async def chat(body: ChatRequest, llm: LLMDep) -> ChatResponse:
    return ChatResponse(reply=await llm.complete(body.message, system=SYSTEM_PROMPT))
