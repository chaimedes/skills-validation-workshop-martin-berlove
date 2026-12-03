"""Comprehensive test suite for the ADK Astrology & Tarot Multi-Agent System."""

from __future__ import annotations

import os
import pytest
import datetime

from app.astrology_calculator import (
    parse_birth_date,
    calculate_western_zodiac,
    calculate_chinese_zodiac,
    calculate_numerology_life_path,
    calculate_full_astrology_profile,
    get_astrological_prediction,
)
from app.mcp_server import mcp_server
from app.agent import (
    root_agent,
    astrology_calculator_agent,
    tarot_agent,
)
from app.tools import (
    create_astrology_mcp_toolset,
    create_tarot_mcp_toolset,
    direct_compute_western_zodiac,
    direct_compute_chinese_zodiac,
    direct_compute_numerology,
    direct_compute_full_astrology,
    direct_compute_astrological_prediction,
)


# ============================================================================
# 1. Astrology Calculator & Math Engine Tests
# ============================================================================

def test_parse_birth_date_formats():
    """Verifies flexible date parsing across common formats."""
    expected = datetime.date(1990, 5, 15)
    assert parse_birth_date("1990-05-15") == expected
    assert parse_birth_date("1990/05/15") == expected
    assert parse_birth_date("05/15/1990") == expected
    assert parse_birth_date("May 15, 1990") == expected
    assert parse_birth_date("15 May 1990") == expected
    assert parse_birth_date("May 15th, 1990") == expected


def test_calculate_western_zodiac_taurus():
    """Verifies Western zodiac computation for Taurus."""
    result = calculate_western_zodiac("1990-05-15")
    assert result["sun_sign"] == "Taurus"
    assert result["element"] == "Earth"
    assert result["modality"] == "Fixed"
    assert result["ruling_planet"] == "Venus"
    assert result["glyph"] == "♉"
    assert len(result["strengths"]) > 0
    assert "cosmic_motto" in result


def test_calculate_western_zodiac_all_signs():
    """Verifies each zodiac sign is correctly mapped across the calendar."""
    dates_and_signs = [
        ("2000-01-10", "Capricorn"),
        ("2000-02-05", "Aquarius"),
        ("2000-03-10", "Pisces"),
        ("2000-04-05", "Aries"),
        ("2000-05-10", "Taurus"),
        ("2000-06-05", "Gemini"),
        ("2000-07-10", "Cancer"),
        ("2000-08-05", "Leo"),
        ("2000-09-10", "Virgo"),
        ("2000-10-05", "Libra"),
        ("2000-11-10", "Scorpio"),
        ("2000-12-05", "Sagittarius"),
        ("2000-12-25", "Capricorn"),
    ]
    for date_str, expected_sign in dates_and_signs:
        res = calculate_western_zodiac(date_str)
        assert res["sun_sign"] == expected_sign, f"Failed for {date_str}: expected {expected_sign}, got {res['sun_sign']}"


def test_calculate_chinese_zodiac():
    """Verifies Chinese Zodiac animal and Wu Xing element calculations."""
    # 1990 is Yang Metal Horse
    res = calculate_chinese_zodiac("1990-05-15")
    assert res["animal"] == "Horse"
    assert res["five_element"] == "Metal"
    assert res["polarity"] == "Yang"
    assert res["glyph"] == "🐎"

    # 1984 is Yang Wood Rat
    res_84 = calculate_chinese_zodiac("1984-08-10")
    assert res_84["animal"] == "Rat"
    assert res_84["five_element"] == "Wood"
    assert res_84["polarity"] == "Yang"


def test_calculate_numerology_life_path():
    """Verifies Life Path number reduction and calculation steps."""
    # 1990-05-15:
    # Month: 5
    # Day: 1+5 = 6
    # Year: 1+9+9+0 = 19 -> 1+9 = 10 -> 1
    # Total: 5 + 6 + 1 = 12 -> 1 + 2 = 3 (The Creative Communicator)
    res = calculate_numerology_life_path("1990-05-15")
    assert res["life_path_number"] == 3
    assert "Creative" in res["title"]
    assert len(res["calculation_steps"]) >= 4


def test_calculate_full_astrology_profile():
    """Verifies composite astrological profile synthesis."""
    profile = calculate_full_astrology_profile("1990-05-15")
    assert "western_zodiac" in profile
    assert "chinese_zodiac" in profile
    assert "numerology" in profile
    assert profile["western_zodiac"]["sun_sign"] == "Taurus"
    assert profile["chinese_zodiac"]["animal"] == "Horse"
    assert profile["numerology"]["life_path_number"] == 3


def test_get_astrological_prediction():
    """Verifies astrological predictions for a birth profile."""
    pred = get_astrological_prediction("1990-05-15")
    assert pred["sun_sign"] == "Taurus"
    assert pred["element"] == "Earth"
    assert "cosmic_focus" in pred
    assert "planetary_climate" in pred
    assert "actionable_guidance" in pred
    assert "empowering_affirmation" in pred


# ============================================================================
# 2. Custom MCP Server Tool Registration Tests
# ============================================================================

@pytest.mark.asyncio
async def test_mcp_server_tool_registrations():
    """Verifies that all required astrological calculation tools are registered on the MCP server."""
    tools = await mcp_server.list_tools()
    tool_names = [t.name for t in tools]

    expected_tools = [
        "compute_western_zodiac",
        "compute_chinese_zodiac",
        "compute_numerology_life_path",
        "compute_full_astrology_profile",
        "compute_astrological_prediction",
    ]
    for expected in expected_tools:
        assert expected in tool_names, f"Expected tool '{expected}' not found in MCP server tool registry"


# ============================================================================
# 3. Direct Tools & Fallbacks Tests
# ============================================================================

def test_direct_tools():
    """Verifies direct python calculation tools."""
    assert direct_compute_western_zodiac("1990-05-15")["sun_sign"] == "Taurus"
    assert direct_compute_chinese_zodiac("1990-05-15")["animal"] == "Horse"
    assert direct_compute_numerology("1990-05-15")["life_path_number"] == 3
    assert direct_compute_full_astrology("1990-05-15")["western_zodiac"]["sun_sign"] == "Taurus"
    assert direct_compute_astrological_prediction("1990-05-15")["sun_sign"] == "Taurus"


# ============================================================================
# 4. Multi-Agent Hierarchy & Topology Tests
# ============================================================================

def test_subagents_and_root_agent_structure():
    """Verifies ADK agent configuration, tool attachments, and subagent hierarchy."""
    # Astrology Subagent
    assert astrology_calculator_agent.name == "astrology_calculator_subagent"
    assert len(astrology_calculator_agent.tools) > 0

    # Tarot Subagent
    assert tarot_agent.name == "tarot_subagent"
    assert len(tarot_agent.tools) > 0

    # Root Coordinator
    assert root_agent.name == "astrology_coordinator_agent"
    assert len(root_agent.sub_agents) == 2
    assert astrology_calculator_agent in root_agent.sub_agents
    assert tarot_agent in root_agent.sub_agents


# ============================================================================
# 5. End-to-End Live Integration Test with ADK Runner (ADC)
# ============================================================================

@pytest.mark.asyncio
async def test_end_to_end_astrology_coordinator_runner():
    """Executes an end-to-end multi-agent run with live Gemini / ADC."""
    from google.adk.runners import InMemoryRunner
    from google.genai import types

    app_name = "app"
    runner = InMemoryRunner(agent=root_agent, app_name=app_name)
    user_id = "test_user_e2e"
    session = await runner.session_service.create_session(app_name=app_name, user_id=user_id)

    prompt = "I was born on May 15, 1990. Please provide my astrological signs, Chinese zodiac, Life Path number, tarot birth cards, and cosmic prediction."
    msg = types.Content(role="user", parts=[types.Part(text=prompt)])

    accumulated_text = ""
    async for event in runner.run_async(user_id=user_id, session_id=session.id, new_message=msg):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if getattr(part, "text", None):
                    accumulated_text += part.text

    assert len(accumulated_text) > 0
    lower_text = accumulated_text.lower()
    assert "taurus" in lower_text
    assert "horse" in lower_text or "chinese" in lower_text or "zodiac" in lower_text
    assert "3" in lower_text or "life path" in lower_text
    assert "world" in lower_text or "empress" in lower_text or "tarot" in lower_text
