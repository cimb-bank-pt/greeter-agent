"""The agent calls models only through LiteLLM, and the runner returns the final text."""

import asyncio
from collections.abc import AsyncGenerator

from google.adk.models.base_llm import BaseLlm
from google.adk.models.lite_llm import LiteLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types

from app import agent


def test_model_goes_through_litellm():
    model = agent.root_agent.model
    assert isinstance(model, LiteLlm)
    assert model.model == "openai/gemini-3.5-flash-sg"


class FakeLlm(BaseLlm):
    model: str = "fake"

    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text="Halo, selamat datang!")])
        )


def test_greet_returns_final_text(monkeypatch):
    monkeypatch.setattr(agent.root_agent, "model", FakeLlm())
    monkeypatch.setattr(agent, "_runner", None)
    text = asyncio.run(agent.greet("s1", "Halo", "u1"))
    assert text == "Halo, selamat datang!"
