"""Comprehensive automated tests for ADK Weather Prediction Agent."""

import pytest
import asyncio
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import (
    WeatherPredictionCoordinator,
    WeatherResearcherAgent,
    WeatherValidatorAgent,
    WeatherRefinerAgent,
    root_agent,
)
from app.tools import (
    fetch_current_weather,
    fetch_forecast_signals,
    validate_weather_consistency,
)


@pytest.mark.asyncio
async def test_tools():
    """Verify that meteorological tools return well-structured telemetry."""
    # 1. Fetch current weather
    curr = fetch_current_weather("Seattle")
    assert curr["status"] == "success"
    assert "temperature_c" in curr
    assert "temperature_f" in curr
    assert "humidity_percent" in curr
    assert "pressure_hpa" in curr
    assert "condition" in curr

    # 2. Fetch forecast signals
    fc = fetch_forecast_signals("Seattle", "tomorrow")
    assert fc["status"] == "success"
    assert "estimated_temp_min_c" in fc
    assert "estimated_temp_max_c" in fc
    assert "likely_condition" in fc
    assert "precipitation_probability_percent" in fc

    # 3. Validation tool
    val = validate_weather_consistency(curr, fc)
    assert val["status"] == "success"
    assert val["is_valid"] is True
    assert val["confidence_level"] in ["HIGH", "MEDIUM", "LOW", "MODERATE / OUTLOOK"]
    assert 0.0 <= val["confidence_score"] <= 1.0


@pytest.mark.asyncio
async def test_greeting_and_prompt():
    """Verify that initial/unclear queries prompt user for area and future time."""
    session_service = InMemorySessionService()
    user_id = "test_user_greet"
    session_id = "test_session_greet"
    app_name = "app"

    await session_service.create_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )
    runner = Runner(agent=root_agent, app_name=app_name, session_service=session_service)

    events = []
    async for ev in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(
            role="user",
            parts=[types.Part.from_text(text="Hello!")]
        ),
    ):
        events.append(ev)

    session = await session_service.get_session(app_name=app_name, user_id=user_id, session_id=session_id)
    assert session.state["workflow_status"] == "idle"

    # Verify greeting text exists
    resp_text = events[-1].content.parts[0].text
    assert "Welcome to the **ADK Weather Prediction Agent**" in resp_text
    assert "location" in resp_text.lower()


@pytest.mark.asyncio
async def test_full_weather_agent_workflow():
    """Verify complete end-to-end multi-agent workflow:
    1. User submits request
    2. Subagents research, validate, and refine into prediction
    3. Session state passes data between subagents
    4. User rejects prediction with feedback -> pipeline re-runs
    5. User accepts revised prediction -> saved to history and prompts for next
    6. User submits second request -> pipeline processes second prediction
    """
    session_service = InMemorySessionService()
    user_id = "test_user"
    session_id = "test_session_1"
    app_name = "app"

    await session_service.create_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )
    runner = Runner(agent=root_agent, app_name=app_name, session_service=session_service)

    # ---------------------------------------------------------
    # Step 1: Initial query for Seattle tomorrow
    # ---------------------------------------------------------
    events = []
    async for ev in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(
            role="user",
            parts=[types.Part.from_text(text="Predict weather for Seattle tomorrow")]
        ),
    ):
        events.append(ev)

    session = await session_service.get_session(app_name=app_name, user_id=user_id, session_id=session_id)
    
    # Verify subagent task division and state passing
    assert "weather_research" in session.state, "Researcher subagent did not populate session state"
    assert "weather_validation" in session.state, "Validator subagent did not populate session state"
    assert "final_prediction" in session.state, "Refiner subagent did not populate session state"
    assert session.state["workflow_status"] == "awaiting_approval"

    research = session.state["weather_research"]
    assert research["target_location"] == "Seattle"
    assert "current_weather" in research
    assert "forecast_data" in research

    validation = session.state["weather_validation"]
    assert validation["is_valid"] is True
    assert validation["confidence_level"] is not None

    pred = session.state["final_prediction"]
    assert "predicted_condition" in pred
    assert "temp_range_f" in pred
    assert "temp_range_c" in pred

    # ---------------------------------------------------------
    # Step 2: User Rejects with feedback (testing re-run loop)
    # ---------------------------------------------------------
    reject_events = []
    async for ev in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(
            role="user",
            parts=[types.Part.from_text(text="Reject, that seems too cold for this time of year")]
        ),
    ):
        reject_events.append(ev)

    session = await session_service.get_session(app_name=app_name, user_id=user_id, session_id=session_id)
    assert session.state["retry_count"] == 1
    assert "too cold" in session.state.get("rejection_feedback", "").lower()
    assert session.state["workflow_status"] == "awaiting_approval"
    
    # Verify updated prediction incorporates feedback
    updated_pred = session.state["final_prediction"]
    assert "Updated Prediction" in updated_pred["presentation_text"]

    # ---------------------------------------------------------
    # Step 3: User Accepts prediction
    # ---------------------------------------------------------
    accept_events = []
    async for ev in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(
            role="user",
            parts=[types.Part.from_text(text="Accept, this updated prediction looks very reasonable!")]
        ),
    ):
        accept_events.append(ev)

    session = await session_service.get_session(app_name=app_name, user_id=user_id, session_id=session_id)
    assert session.state["workflow_status"] == "accepted"
    assert len(session.state["prediction_history"]) == 1
    assert session.state["current_request"] is None

    # Check that response prompted for next prediction
    last_text = ""
    for ev in accept_events:
        if ev.content and ev.content.parts:
            for p in ev.content.parts:
                if getattr(p, "text", None):
                    last_text = p.text
    assert "Next Request" in last_text or "What area" in last_text

    # ---------------------------------------------------------
    # Step 4: User submits subsequent request for Paris next weekend
    # ---------------------------------------------------------
    next_events = []
    async for ev in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(
            role="user",
            parts=[types.Part.from_text(text="What is the weather forecast for Paris next weekend?")]
        ),
    ):
        next_events.append(ev)

    session = await session_service.get_session(app_name=app_name, user_id=user_id, session_id=session_id)
    assert session.state["current_request"]["location"] == "Paris"
    assert session.state["workflow_status"] == "awaiting_approval"
    assert "Paris" in session.state["final_prediction"]["location"]
    assert len(session.state["prediction_history"]) == 1


if __name__ == "__main__":
    asyncio.run(test_tools())
    asyncio.run(test_greeting_and_prompt())
    asyncio.run(test_full_weather_agent_workflow())
