"""Custom MCP Server exposing astrological calculation tools.

Stands up an MCP server that exposes python functions to calculate:
- Western zodiac signs, symbols, elements, modalities, and decans
- Chinese zodiac animals, elements, and polarity
- Numerology Life Path numbers and reduction formulas
- Full composite astrological profiles
- Tailored astrological predictions and planetary guidance
"""

from __future__ import annotations

import os
import sys

from mcp.server.mcpserver import MCPServer

from app.astrology_calculator import (
    calculate_western_zodiac,
    calculate_chinese_zodiac,
    calculate_numerology_life_path,
    calculate_full_astrology_profile,
    get_astrological_prediction,
)

# Initialize the custom MCP Server
mcp_server = MCPServer(
    name="astrology-calculator-mcp-server",
    instructions="Provides astrological, zodiac, and numerological calculations based on birth dates.",
)


@mcp_server.tool()
def compute_western_zodiac(birth_date: str) -> dict:
    """Calculates Western zodiac sun sign, element, modality, ruling planet, glyph, and decan.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990', '05/15/1990').

    Returns:
        dict containing sun_sign, symbol, glyph, element, modality, ruling_planet,
        astrological_house, decan, strengths, growth_areas, and cosmic_motto.
    """
    return calculate_western_zodiac(birth_date)


@mcp_server.tool()
def compute_chinese_zodiac(birth_date: str) -> dict:
    """Calculates Chinese Zodiac Animal, Lunar Element (Wu Xing), and Yin/Yang polarity.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990', '05/15/1990').

    Returns:
        dict containing lunar_year, animal, glyph, five_element, polarity,
        sign_title, and archetype_traits.
    """
    return calculate_chinese_zodiac(birth_date)


@mcp_server.tool()
def compute_numerology_life_path(birth_date: str) -> dict:
    """Calculates Numerology Life Path Number with detailed reduction breakdown and meaning.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990', '05/15/1990').

    Returns:
        dict containing life_path_number, title, description, calculation_steps,
        and is_master_number.
    """
    return calculate_numerology_life_path(birth_date)


@mcp_server.tool()
def compute_full_astrology_profile(birth_date: str) -> dict:
    """Calculates full composite astrological profile (Western Zodiac + Chinese Zodiac + Numerology).

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990', '05/15/1990').

    Returns:
        dict containing comprehensive western_zodiac, chinese_zodiac, numerology,
        and cosmic_synergy_summary.
    """
    return calculate_full_astrology_profile(birth_date)


@mcp_server.tool()
def compute_astrological_prediction(birth_date: str, period: str = "current") -> dict:
    """Generates astrological forecast, transit themes, actionable guidance, and affirmations.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990', '05/15/1990').
        period: Forecast period such as 'current', 'monthly', or 'yearly'.

    Returns:
        dict containing cosmic_focus, planetary_climate, actionable_guidance,
        empowering_affirmation, and favorable_aspects.
    """
    return get_astrological_prediction(birth_date, period=period)


def main():
    """Runs the custom MCP server over stdio transport."""
    mcp_server.run(transport="stdio")


if __name__ == "__main__":
    main()
