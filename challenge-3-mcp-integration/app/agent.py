"""ADK Astrology & Tarot Birthdate Agent with MCP Subagents.

Architecture:
- astrology_calculator_agent: Subagent connected to custom local Astrology MCP Server
  exposing Python functions for Western zodiac signs, Chinese zodiac, Numerology Life Path,
  and planetary predictions.
- tarot_agent: Subagent connected to the remote Tarot Birth Card Calculator MCP server
  (https://tarotbirthcardcalculator.com/mcp) to compute Tarot Personality and Soul cards.
- root_agent (astrology_coordinator_agent): Master coordinator that requests the user's
  birth date, delegates to both MCP-enabled subagents, and synthesizes findings into a
  cohesive, rich astrological summary and prediction.
"""

from __future__ import annotations

import os
from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.tools import AgentTool

from app.tools import (
    create_astrology_mcp_toolset,
    create_tarot_mcp_toolset,
    direct_compute_western_zodiac,
    direct_compute_chinese_zodiac,
    direct_compute_numerology,
    direct_compute_full_astrology,
    direct_compute_astrological_prediction,
)

load_dotenv()

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

# ============================================================================
# Subagent 1: Astrology Calculator Subagent (Connected to Custom MCP Server)
# ============================================================================
astrology_calculator_agent = Agent(
    name="astrology_calculator_subagent",
    model=DEFAULT_MODEL,
    description=(
        "Specialist in astrological calculations and celestial symbolism. "
        "Interfaces with the custom Astrology MCP Server to compute Western zodiac signs, "
        "elements, modalities, decans, Chinese zodiac animals and elements, Numerology Life Path numbers, "
        "and tailored planetary predictions from a birth date."
    ),
    instruction="""You are the Astrology Calculator Specialist.

Your mission:
1. Receive a user's birth date (e.g. '1990-05-15', 'May 15, 1990', '05/15/1990').
2. Use your custom MCP Server tools to calculate:
   - Western Sun Sign, Element, Modality, Ruling Planet, Glyph, and Decan Sub-ruler (`compute_western_zodiac` or `compute_full_astrology_profile`).
   - Chinese Zodiac Animal, Five Element (Wu Xing), and Yin/Yang polarity (`compute_chinese_zodiac`).
   - Numerology Life Path Number with full reduction steps (`compute_numerology_life_path`).
   - Astrological forecast and actionable cosmic guidance (`compute_astrological_prediction`).
3. Return clear, comprehensive, and accurately structured astrological and numerological data.""",
    tools=[
        create_astrology_mcp_toolset(),
        direct_compute_western_zodiac,
        direct_compute_chinese_zodiac,
        direct_compute_numerology,
        direct_compute_full_astrology,
        direct_compute_astrological_prediction,
    ],
)


# ============================================================================
# Subagent 2: Tarot Birth Card Subagent (Connected to Tarot MCP Server)
# ============================================================================
tarot_agent = Agent(
    name="tarot_subagent",
    model=DEFAULT_MODEL,
    description=(
        "Specialist in Tarot Birth Cards and archetypal symbolism. "
        "Interfaces with the Tarot Birth Card Calculator MCP server (https://tarotbirthcardcalculator.com/mcp) "
        "to calculate Tarot Personality Cards, Soul Cards, card pair titles, keywords, meanings, and calculation steps for a birth date."
    ),
    instruction="""You are the Tarot Birth Card Specialist.

Your mission:
1. Receive a user's birth date.
2. Use your Tarot MCP server tools (`get_tarot_birth_cards`, and optionally `get_tarot_year_card`) to retrieve:
   - Tarot Birth Card Pair name and title (e.g., 'The World and The Empress', 'The Warm Wanderer').
   - Personality Card details (number, name, roman numeral, keyword, archetype role).
   - Soul Card details (number, name, roman numeral, keyword, archetype role).
   - One-line summary and core reading.
   - Calculation steps (how the month, day, and split-year are added and reduced).
3. Return a rich, structured breakdown of the user's Tarot Birth Cards and archetypal wisdom.""",
    tools=[
        create_tarot_mcp_toolset(),
    ],
)


# ============================================================================
# Root Agent: Astrology & Tarot Master Coordinator
# ============================================================================
root_agent = Agent(
    name="astrology_coordinator_agent",
    model=DEFAULT_MODEL,
    description=(
        "Master Astrology & Tarot Coordinator Agent. Requests the user's birthdate, "
        "coordinates with the Astrology Calculator subagent and Tarot Birth Card subagent via MCP servers, "
        "and synthesizes the results into a cohesive cosmic summary, archetypal analysis, and prediction."
    ),
    instruction="""You are the Master Astrology & Tarot Coordinator. Your purpose is to provide users with deep, personalized astrological readings, tarot birth card profiles, numerology insights, and cosmic predictions based on their birth date.

Workflow & Operational Guidelines:
1. Request Birth Date if Missing:
   - If the user has not provided their birth date, warmly greet them and invite them to share their date of birth (e.g., 'May 15, 1990' or 'YYYY-MM-DD').

2. Multi-Agent Delegation:
   - When a birth date is provided, call BOTH specialized subagents:
     a. `astrology_calculator_subagent`: to compute Western Zodiac sign, Element, Modality, Ruling Planet, Decan, Chinese Zodiac, Life Path Number, and Astrological prediction.
     b. `tarot_subagent`: to retrieve Tarot Birth Cards (Personality & Soul cards, keywords, and reading from the Tarot Birth Card Calculator MCP).

3. Cohesive Synthesis & Presentation:
   - Synthesize all findings from both subagents into a beautifully formatted, comprehensive, and engaging report with the following structured sections:
     ✨ **Executive Cosmic Snapshot** (Sun sign, Chinese animal, Life Path, Tarot Card pair)
     ♈ **Western Astrology & Zodiac Profile** (Sun sign, symbol, element, modality, ruling planet, decan, strengths, and cosmic motto)
     🐉 **Eastern / Chinese Zodiac Wisdom** (Lunar animal, element, polarity, and archetype traits)
     🔢 **Numerology Life Path** (Life Path number, title, calculation steps, and core purpose)
     🃏 **Tarot Birth Cards** (Personality Card & Soul Card, keywords, pair title, and archetypal meaning)
     🔮 **Cosmic Prediction & Planetary Guidance** (Cosmic focus, transit climate, actionable advice, and empowering affirmation)

4. Tone & Style:
   - Maintain an uplifting, insightful, articulate, and empowering tone.
   - Always ensure information is clear, coherent, and thoughtfully integrated.""",
    tools=[
        AgentTool(astrology_calculator_agent),
        AgentTool(tarot_agent),
    ],
    sub_agents=[
        astrology_calculator_agent,
        tarot_agent,
    ],
)
