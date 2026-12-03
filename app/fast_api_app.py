"""HTTP entry point for aix-agent-greeter.

Run locally:  uvicorn app.fast_api_app:app --port 8080 --reload
"""

import logging
import os
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.agent import greet
from app.config import settings
from app.telemetry import setup_tracing

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(settings.APP_NAME)

APP_VERSION = "1.2.1"

app = FastAPI(title="Athena Greeter Agent", version=APP_VERSION)
setup_tracing(app)

# Same id rule as the other Athena agents (Vertex AI session id pattern).
ID_PATTERN = r"^[A-Za-z0-9_-]{1,128}$"


class ChatRequest(BaseModel):
    session_id: str = Field(pattern=ID_PATTERN)
    user_id: str = Field(default="guest-customer", pattern=ID_PATTERN)
    message: str = Field(min_length=1, max_length=8000)


class ChatResponse(BaseModel):
    session_id: str
    response: str
    status: Literal["success", "error"] = "success"


@app.get("/health")
async def health_check():
    """Liveness probe and revision check.

    `revision` is the Cloud Run revision (K_REVISION). The Control Tower eval
    runner reads it to make sure it tests the revision that was deployed.
    """
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "version": APP_VERSION,
        "revision": os.environ.get("K_REVISION"),
    }


@app.post("/v1/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        text = await greet(request.session_id, request.message, request.user_id)
    except Exception:
        logger.exception("chat failed for session %s", request.session_id)
        text = ""

    if not text:
        body = ChatResponse(
            session_id=request.session_id,
            response="The greeter is not available now. Please try again.",
            status="error",
        )
        return JSONResponse(status_code=502, content=body.model_dump())

    return ChatResponse(session_id=request.session_id, response=text)
