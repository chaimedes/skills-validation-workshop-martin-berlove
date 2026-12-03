"""Weather Prediction ADK Agent with Subagents, Workflow, and Session State Management.

This module implements:
1. WeatherResearcherAgent: Researches location and forecast data using weather tools.
2. WeatherValidatorAgent: Validates meteorological consistency against data & user feedback.
3. WeatherRefinerAgent: Refines findings into a clear, concise prediction communicated to user.
4. WeatherPredictionCoordinator (root_agent): Orchestrates user interactions, manages review cycles (accept/reject),
   re-runs predictions upon rejection, and prompts for the next prediction upon acceptance.
"""

from __future__ import annotations
import os
import re
from typing import AsyncGenerator, Dict, Any, Optional, List
from pydantic import Field
from dotenv import load_dotenv

from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event, EventActions
from google.genai import types

from app.tools import (
    fetch_current_weather,
    fetch_forecast_signals,
    validate_weather_consistency,
)
from app.state_models import (
    ResearchFindings,
    ValidationReport,
    FinalWeatherPrediction,
)

load_dotenv()

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")


# ============================================================================
# Subagent 1: Weather Researcher
# ============================================================================
class WeatherResearcherAgent(BaseAgent):
    """Subagent responsible for researching current weather and forecast telemetry."""

    def __init__(self, name: str = "weather_researcher", **kwargs):
        super().__init__(
            name=name,
            description="Researches current weather telemetry and forecast models for a requested location and time.",
            **kwargs
        )

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        req = ctx.session.state.get("current_request", {})
        location = req.get("location", "New York")
        target_time = req.get("target_time", "tomorrow")
        rejection_feedback = ctx.session.state.get("rejection_feedback")

        # 1. Research current weather observations
        current_data = fetch_current_weather(location=location)

        # 2. Research forecast models & indicators
        forecast_data = fetch_forecast_signals(location=location, target_time=target_time)

        # Apply feedback adjustments if this is a re-run
        adjustments = None
        if rejection_feedback:
            adjustments = f"Adjusted research parameters incorporating feedback: '{rejection_feedback}'"
            low_feedback = rejection_feedback.lower()
            if "warmer" in low_feedback or "hot" in low_feedback or "too cold" in low_feedback:
                forecast_data["estimated_temp_min_c"] += 2.0
                forecast_data["estimated_temp_max_c"] += 3.0
                forecast_data["estimated_temp_min_f"] = round((forecast_data["estimated_temp_min_c"] * 9/5) + 32, 1)
                forecast_data["estimated_temp_max_f"] = round((forecast_data["estimated_temp_max_c"] * 9/5) + 32, 1)
            elif "colder" in low_feedback or "cool" in low_feedback or "too hot" in low_feedback:
                forecast_data["estimated_temp_min_c"] -= 2.0
                forecast_data["estimated_temp_max_c"] -= 3.0
                forecast_data["estimated_temp_min_f"] = round((forecast_data["estimated_temp_min_c"] * 9/5) + 32, 1)
                forecast_data["estimated_temp_max_f"] = round((forecast_data["estimated_temp_max_c"] * 9/5) + 32, 1)

        research_findings = {
            "target_location": location,
            "target_time": target_time,
            "current_weather": current_data,
            "forecast_data": forecast_data,
            "rejection_adjustments_applied": adjustments,
            "research_summary": (
                f"Researched {current_data.get('location', location)}: current {current_data.get('condition')} "
                f"at {current_data.get('temperature_f')}°F ({current_data.get('temperature_c')}°C), "
                f"humidity {current_data.get('humidity_percent')}%, pressure {current_data.get('pressure_hpa')} hPa. "
                f"Target forecast for {target_time}: {forecast_data.get('likely_condition')} "
                f"({forecast_data.get('estimated_temp_min_f')}°F - {forecast_data.get('estimated_temp_max_f')}°F)."
            )
        }

        # Pass research findings to session state
        yield Event(
            author=self.name,
            content=types.Content(
                parts=[types.Part.from_text(
                    text=f"🔬 [Researcher Subagent] Gathered meteorological data for {location} ({target_time})."
                )]
            ),
            actions=EventActions(
                state_delta={"weather_research": research_findings}
            )
        )


# ============================================================================
# Subagent 2: Weather Validator
# ============================================================================
class WeatherValidatorAgent(BaseAgent):
    """Subagent responsible for validating meteorological consistency and confidence."""

    def __init__(self, name: str = "weather_validator", **kwargs):
        super().__init__(
            name=name,
            description="Validates meteorological data consistency, thermodynamic plausibility, and user feedback.",
            **kwargs
        )

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        research = ctx.session.state.get("weather_research", {})
        rejection_feedback = ctx.session.state.get("rejection_feedback")
        current_data = research.get("current_weather", {})
        forecast_data = research.get("forecast_data", {})

        validation_result = validate_weather_consistency(
            current_weather=current_data,
            forecast_data=forecast_data,
            rejection_feedback=rejection_feedback
        )

        # Pass validation report to session state
        yield Event(
            author=self.name,
            content=types.Content(
                parts=[types.Part.from_text(
                    text=f"⚖️ [Validator Subagent] Data validation complete. Confidence: {validation_result.get('confidence_level')} ({int(validation_result.get('confidence_score', 0.8)*100)}%)."
                )]
            ),
            actions=EventActions(
                state_delta={"weather_validation": validation_result}
            )
        )


# ============================================================================
# Subagent 3: Weather Refiner
# ============================================================================
class WeatherRefinerAgent(BaseAgent):
    """Subagent responsible for refining findings into a user-friendly prediction report."""

    def __init__(self, name: str = "weather_refiner", **kwargs):
        super().__init__(
            name=name,
            description="Synthesizes researched and validated weather telemetry into a clear, concise prediction for the user.",
            **kwargs
        )

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        req = ctx.session.state.get("current_request", {})
        research = ctx.session.state.get("weather_research", {})
        validation = ctx.session.state.get("weather_validation", {})
        retry_count = ctx.session.state.get("retry_count", 0)

        loc_name = research.get("current_weather", {}).get("location", req.get("location", "Requested Area"))
        target_time = req.get("target_time", "the requested time")
        curr = research.get("current_weather", {})
        fc = research.get("forecast_data", {})

        min_f, max_f = fc.get("estimated_temp_min_f", 60.0), fc.get("estimated_temp_max_f", 72.0)
        min_c, max_c = fc.get("estimated_temp_min_c", 15.0), fc.get("estimated_temp_max_c", 22.0)
        condition = fc.get("likely_condition", "Partly cloudy")
        precip_chance = fc.get("precipitation_probability_percent", 20)
        confidence = validation.get("confidence_level", "HIGH")
        conf_score = int(validation.get("confidence_score", 0.85) * 100)

        re_run_banner = ""
        if retry_count > 0:
            re_run_banner = f"🔄 **Updated Prediction (Re-evaluation Attempt #{retry_count})**\n\n"

        prediction_text = (
            f"{re_run_banner}"
            f"🌤️ **Weather Prediction for {loc_name} ({target_time})**\n\n"
            f"• **Current Conditions**: {curr.get('condition', 'N/A')} at {curr.get('temperature_f', 'N/A')}°F ({curr.get('temperature_c', 'N/A')}°C), Humidity: {curr.get('humidity_percent', 'N/A')}%, Pressure: {curr.get('pressure_hpa', 'N/A')} hPa\n"
            f"• **Predicted Weather**: {condition}\n"
            f"• **Estimated Temperature Range**: {min_f}°F – {max_f}°F ({min_c}°C – {max_c}°C)\n"
            f"• **Precipitation Probability**: {precip_chance}%\n"
            f"• **Confidence Level**: {confidence} ({conf_score}%)\n"
            f"• **Meteorological Insights**: {validation.get('validation_notes', ['Consistent with seasonal models'])[0]}\n\n"
            f"---\n"
            f"🔍 **Reasonableness Check**: Please review this estimate. Do you **accept** or **reject** this prediction? "
            f"(Reply with 'accept' or 'reject' along with any feedback)."
        )

        final_prediction_data = {
            "location": loc_name,
            "target_time": target_time,
            "predicted_condition": condition,
            "temp_range_f": f"{min_f}°F - {max_f}°F",
            "temp_range_c": f"{min_c}°C - {max_c}°C",
            "precipitation_chance_percent": precip_chance,
            "confidence_level": confidence,
            "confidence_score": conf_score,
            "presentation_text": prediction_text
        }

        yield Event(
            author=self.name,
            content=types.Content(
                parts=[types.Part.from_text(text=prediction_text)]
            ),
            actions=EventActions(
                state_delta={
                    "final_prediction": final_prediction_data,
                    "workflow_status": "awaiting_approval"
                }
            )
        )


# ============================================================================
# Root Coordinator Agent: WeatherPredictionCoordinator
# ============================================================================
class WeatherPredictionCoordinator(BaseAgent):
    """Root Coordinator Agent that manages user interactions, delegates to subagents via session state,
    handles user review (accept/reject), re-runs upon rejection, and prompts for subsequent requests.
    """

    researcher: WeatherResearcherAgent = Field(
        default_factory=lambda: WeatherResearcherAgent(name="researcher")
    )
    validator: WeatherValidatorAgent = Field(
        default_factory=lambda: WeatherValidatorAgent(name="validator")
    )
    refiner: WeatherRefinerAgent = Field(
        default_factory=lambda: WeatherRefinerAgent(name="refiner")
    )

    def __init__(self, name: str = "weather_prediction_coordinator", **kwargs):
        researcher = WeatherResearcherAgent(name="researcher")
        validator = WeatherValidatorAgent(name="validator")
        refiner = WeatherRefinerAgent(name="refiner")

        super().__init__(
            name=name,
            description="Root coordinator for weather prediction research, validation, refinement, and review workflow.",
            sub_agents=[researcher, validator, refiner],
            researcher=researcher,
            validator=validator,
            refiner=refiner,
            **kwargs
        )

    def _parse_prediction_request(self, text: str) -> Optional[Dict[str, str]]:
        """Extracts location and target time from user query."""
        cleaned = text.strip()
        low = cleaned.lower()

        patterns = [
            r"(?:predict|what is|how is|check|forecast|weather for|weather in)\s+(?:the\s+weather\s+in\s+|the\s+weather\s+for\s+|in\s+|for\s+)?([A-Za-z\s,\.\-]+?)(?:\s+(?:at|on|for|in|this|next|tomorrow|tonight)\s+(.+)|$)",
            r"([A-Za-z\s,\.\-]+?)\s+(tomorrow|tonight|next\s+week|this\s+weekend|next\s+weekend|in\s+\d+\s+days?|next\s+\w+)",
        ]

        common_cities = ["seattle", "new york", "san francisco", "london", "paris", "tokyo", "chicago", "boston", "miami", "austin", "berlin", "sydney"]

        found_city = None
        for city in common_cities:
            if city in low:
                found_city = city.title()
                break

        if found_city:
            time_part = "tomorrow"
            time_matches = ["tomorrow", "tonight", "next week", "next weekend", "this weekend", "in 2 days", "in 3 days", "in 5 days", "in a week"]
            for tm in time_matches:
                if tm in low:
                    time_part = tm
                    break
            return {"location": found_city, "target_time": time_part}

        for pat in patterns:
            match = re.search(pat, cleaned, re.IGNORECASE)
            if match:
                loc = match.group(1).strip()
                t_time = match.group(2).strip() if len(match.groups()) > 1 and match.group(2) else "tomorrow"
                if loc and len(loc) > 1 and not loc.lower().startswith("accept") and not loc.lower().startswith("reject"):
                    return {"location": loc, "target_time": t_time}

        if len(cleaned.split()) <= 4 and not any(w in low for w in ["accept", "reject", "yes", "no", "hello", "hi"]):
            return {"location": cleaned, "target_time": "tomorrow"}

        return None

    def _is_rejection(self, text: str) -> bool:
        low = text.lower().strip()
        reject_words = ["reject", "no", "unreasonable", "unrealistic", "incorrect", "disagree", "wrong", "redo", "re-run", "rerun", "try again"]
        return any(rw in low for rw in reject_words)

    def _is_acceptance(self, text: str) -> bool:
        low = text.lower().strip()
        accept_words = ["accept", "yes", "reasonable", "looks good", "agree", "accurate", "confirm", "accepted", "perfect", "ok", "okay", "great"]
        return any(aw in low for aw in accept_words)

    async def _execute_subagent_pipeline(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        """Executes the subagents sequentially, passing data via session state."""
        # 1. Researcher subagent
        async for ev in self.researcher.run_async(ctx):
            yield ev

        # 2. Validator subagent
        async for ev in self.validator.run_async(ctx):
            yield ev

        # 3. Refiner subagent
        async for ev in self.refiner.run_async(ctx):
            yield ev

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        # Extract user input text
        user_text = ""
        if ctx.session.events:
            for ev in reversed(ctx.session.events):
                if ev.content and ev.content.role == "user" and ev.content.parts:
                    for part in ev.content.parts:
                        if getattr(part, "text", None):
                            user_text = part.text
                            break
                if user_text:
                    break

        status = ctx.session.state.get("workflow_status", "idle")
        current_request = ctx.session.state.get("current_request")

        # ------------------------------------------------------------------
        # SCENARIO 1: Awaiting User Review (Accept / Reject)
        # ------------------------------------------------------------------
        if status == "awaiting_approval" and current_request:
            if self._is_rejection(user_text):
                # User rejected -> capture feedback and re-run subagents
                retry_count = ctx.session.state.get("retry_count", 0) + 1
                ctx.session.state["retry_count"] = retry_count
                ctx.session.state["rejection_feedback"] = user_text
                ctx.session.state["workflow_status"] = "rejected_retrying"

                yield Event(
                    author=self.name,
                    content=types.Content(
                        parts=[types.Part.from_text(
                            text=f"⚠️ Prediction rejected by user with feedback: \"{user_text}\".\n"
                                 f"🔄 Re-evaluating meteorological research and refining prediction model..."
                        )]
                    ),
                    actions=EventActions(
                        state_delta={
                            "retry_count": retry_count,
                            "rejection_feedback": user_text,
                            "workflow_status": "rejected_retrying"
                        }
                    )
                )

                # Re-run the research -> validation -> refinement subagent pipeline
                async for ev in self._execute_subagent_pipeline(ctx):
                    yield ev
                return

            elif self._is_acceptance(user_text):
                # User accepted -> save to history and prompt for next prediction
                final_pred = ctx.session.state.get("final_prediction", {})
                history = list(ctx.session.state.get("prediction_history", []))
                history.append(final_pred)

                yield Event(
                    author=self.name,
                    content=types.Content(
                        parts=[types.Part.from_text(
                            text=(
                                f"✅ **Prediction Accepted!** The forecast for {final_pred.get('location')} ({final_pred.get('target_time')}) has been confirmed and saved to your session records.\n\n"
                                f"🌐 **Next Request**: What area and future time would you like a weather prediction for next? "
                                f"(e.g., *'Predict weather for Paris next weekend'* or *'Tokyo in 3 days'*)"
                            )
                        )]
                    ),
                    actions=EventActions(
                        state_delta={
                            "workflow_status": "accepted",
                            "prediction_history": history,
                            "current_request": None,
                            "rejection_feedback": None,
                            "retry_count": 0
                        }
                    )
                )
                return

        # ------------------------------------------------------------------
        # SCENARIO 2: New Weather Prediction Request
        # ------------------------------------------------------------------
        parsed = self._parse_prediction_request(user_text)
        if parsed:
            # Initialize state for this request
            ctx.session.state["current_request"] = parsed
            ctx.session.state["workflow_status"] = "predicting"
            ctx.session.state["rejection_feedback"] = None
            ctx.session.state["retry_count"] = 0

            yield Event(
                author=self.name,
                content=types.Content(
                    parts=[types.Part.from_text(
                        text=f"📍 Initiating weather prediction workflow for **{parsed['location']}** ({parsed['target_time']})..."
                    )]
                ),
                actions=EventActions(
                    state_delta={
                        "current_request": parsed,
                        "workflow_status": "predicting",
                        "rejection_feedback": None,
                        "retry_count": 0
                    }
                )
            )

            # Run full subagent pipeline
            async for ev in self._execute_subagent_pipeline(ctx):
                yield ev
            return

        # ------------------------------------------------------------------
        # SCENARIO 3: Missing or Unclear Request -> Prompt User
        # ------------------------------------------------------------------
        yield Event(
            author=self.name,
            content=types.Content(
                parts=[types.Part.from_text(
                    text=(
                        "👋 Welcome to the **ADK Weather Prediction Agent**!\n\n"
                        "Please provide the **location** and **future time** for the weather prediction you would like to make.\n"
                        "For example:\n"
                        "• *'Predict weather for Seattle tomorrow'* \n"
                        "• *'What is the forecast for London next weekend?'* \n"
                        "• *'Predict weather for Tokyo in 3 days'*"
                    )
                )]
            ),
            actions=EventActions(state_delta={"workflow_status": "idle"})
        )


# Root agent export for ADK Runner and App
root_agent = WeatherPredictionCoordinator(name="weather_prediction_coordinator")
