"""FastAPI application for Department of Snow Assistant.

Serves ADK, Reasoning Engine, and Gemini Enterprise protocols over HTTP.
Provides /api/stream_reasoning_engine and /api/reasoning_engine endpoints required
by Vertex AI Agent Runtime and Gemini Enterprise workspace integration.
"""

from __future__ import annotations

import inspect
import json
import logging
import os
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Callable

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, encoders, responses
from google.adk.cli.fast_api import get_fast_api_app
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from starlette.concurrency import iterate_in_threadpool, run_in_threadpool

load_dotenv()

from app.agent import root_agent

logger = logging.getLogger("department_of_snow_assistant")
AGENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

session_service = InMemorySessionService()


def _no_op_instrumentor(project_id: str) -> None:
    return None


def get_adk_runtime():
    """Lazily initialize the AdkApp runtime adapter for Reasoning Engine contract."""
    try:
        from agentplatform.frameworks.adk import AdkApp

        runtime = AdkApp(
            agent=root_agent,
            app_name="department_of_snow_assistant",
            session_service_builder=lambda: session_service,
            instrumentor_builder=_no_op_instrumentor,
        )
        runtime.set_up()
        return runtime
    except Exception as e:
        logger.warning(f"Could not initialize AdkApp adapter: {e}")
        return None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name="department_of_snow_assistant",
        auto_create_session=True,
    )
    app.state.runner = runner
    app.state.agent_app_name = "department_of_snow_assistant"
    yield


app: FastAPI = get_fast_api_app(
    agents_dir=AGENT_DIR,
    web=True,
    lifespan=lifespan,
)
app.title = "Alaska Department of Snow Assistant"
app.description = "API for Alaska DOT&PF Winter Storm Operations and Fleet Dispatch Assistant"


# ==============================================================================
# REASONING ENGINE / GEMINI ENTERPRISE HTTP ADAPTER ROUTES
# ==============================================================================

_adk_runtime_instance = None


def _get_runtime():
    global _adk_runtime_instance
    if _adk_runtime_instance is None:
        _adk_runtime_instance = get_adk_runtime()
    return _adk_runtime_instance


@app.post("/api/stream_reasoning_engine")
@app.post("/stream_reasoning_engine")
@app.post("/streamQuery")
@app.post("/:streamQuery")
async def stream_reasoning_engine(request: Request) -> responses.StreamingResponse:
    """Stream response for Reasoning Engine and Gemini Enterprise calls."""
    try:
        body = await request.json()
    except Exception:
        body = {}

    class_method = body.get("class_method", "async_stream_query")
    kwargs = body.get("input") or {}

    rt = _get_runtime()
    if rt is not None and hasattr(rt, class_method):
        method = getattr(rt, class_method)
    elif rt is not None and hasattr(rt, "async_stream_query"):
        method = getattr(rt, "async_stream_query")
    elif rt is not None and hasattr(rt, "stream_query"):
        method = getattr(rt, "stream_query")
    else:
        raise HTTPException(
            status_code=500, detail="Reasoning Engine runtime not available"
        )

    stream = (
        await method(**kwargs)
        if inspect.iscoroutinefunction(method)
        else method(**kwargs)
    )

    async def generator():
        if hasattr(stream, "__aiter__"):
            async for event in stream:
                yield json.dumps(encoders.jsonable_encoder(event)) + "\n"
        else:
            async for event in iterate_in_threadpool(stream):
                yield json.dumps(encoders.jsonable_encoder(event)) + "\n"

    return responses.StreamingResponse(
        content=generator(), media_type="application/json"
    )


@app.post("/api/reasoning_engine")
@app.post("/reasoning_engine")
@app.post("/query")
@app.post("/:query")
async def reasoning_engine_query(request: Request) -> responses.JSONResponse:
    """Synchronous query response for Reasoning Engine and Gemini Enterprise."""
    try:
        body = await request.json()
    except Exception:
        body = {}

    class_method = body.get("class_method", "query")
    kwargs = body.get("input") or {}

    rt = _get_runtime()
    if rt is not None and hasattr(rt, class_method):
        method = getattr(rt, class_method)
    elif rt is not None and hasattr(rt, "query"):
        method = getattr(rt, "query")
    elif rt is not None and hasattr(rt, "async_query"):
        method = getattr(rt, "async_query")
    else:
        raise HTTPException(
            status_code=500, detail="Reasoning Engine runtime not available"
        )

    if inspect.iscoroutinefunction(method):
        output = await method(**kwargs)
    else:
        output = await run_in_threadpool(method, **kwargs)

    return responses.JSONResponse(
        content=encoders.jsonable_encoder({"output": output})
    )


@app.get("/")
async def health_check():
    return {
        "status": "healthy",
        "service": "Alaska Department of Snow Assistant",
        "agent": "department_of_snow_assistant",
        "protocol": "a2a-v1 / reasoning_engine",
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("app.fast_api_app:app", host="0.0.0.0", port=port)
