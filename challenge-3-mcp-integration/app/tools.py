"""Tool definitions and MCP Toolsets for Astrology and Tarot Subagents.

Provides:
- Stdio MCP Toolset connecting to the custom local Astrology MCP Server.
- Streamable HTTP MCP Toolset connecting to the remote Tarot Birth Card Calculator MCP.
- Direct Python fallback functions for deterministic offline testing and reliability.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict

import certifi

# Ensure SSL certificates are available for remote HTTPS MCP connections
os.environ.setdefault("SSL_CERT_FILE", certifi.where())

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

from app.astrology_calculator import (
    calculate_full_astrology_profile,
    calculate_numerology_life_path,
    calculate_western_zodiac,
    calculate_chinese_zodiac,
    get_astrological_prediction,
)

# Remote Tarot Birth Card Calculator MCP URL
TAROT_MCP_SERVER_URL = os.environ.get(
    "TAROT_MCP_SERVER_URL", "https://tarotbirthcardcalculator.com/mcp"
)

# Path to local custom MCP server
APP_DIR = os.path.dirname(os.path.abspath(__file__))
MCP_SERVER_SCRIPT = os.path.join(APP_DIR, "mcp_server.py")


def create_astrology_mcp_toolset() -> McpToolset:
    """Creates an ADK McpToolset connecting to the local custom Astrology MCP Server via stdio."""
    return McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command=sys.executable,
                args=[MCP_SERVER_SCRIPT],
                env=dict(os.environ, PYTHONPATH=os.path.dirname(APP_DIR)),
            )
        )
    )


def create_tarot_mcp_toolset() -> McpToolset:
    """Creates an ADK McpToolset connecting to the remote Tarot Birth Card Calculator MCP server."""
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=TAROT_MCP_SERVER_URL)
    )


# ============================================================================
# Direct Python Function Tools (Callable directly or as fallback)
# ============================================================================

def direct_compute_western_zodiac(birth_date: str) -> Dict[str, Any]:
    """Calculates Western zodiac sign, element, modality, ruling planet, glyph, and decan.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990').
    """
    return calculate_western_zodiac(birth_date)


def direct_compute_chinese_zodiac(birth_date: str) -> Dict[str, Any]:
    """Calculates Chinese Zodiac Animal, Lunar Element, and Yin/Yang polarity.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990').
    """
    return calculate_chinese_zodiac(birth_date)


def direct_compute_numerology(birth_date: str) -> Dict[str, Any]:
    """Calculates Numerology Life Path Number with full reduction steps and meaning.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990').
    """
    return calculate_numerology_life_path(birth_date)


def direct_compute_full_astrology(birth_date: str) -> Dict[str, Any]:
    """Calculates full composite astrological profile including Western, Chinese, and Numerology.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990').
    """
    return calculate_full_astrology_profile(birth_date)


def direct_compute_astrological_prediction(birth_date: str, period: str = "current") -> Dict[str, Any]:
    """Generates astrological forecast, transit themes, actionable guidance, and affirmations.

    Args:
        birth_date: Birth date string (e.g. '1990-05-15', 'May 15, 1990').
        period: Forecast period ('current', 'monthly', 'yearly').
    """
    return get_astrological_prediction(birth_date, period=period)
