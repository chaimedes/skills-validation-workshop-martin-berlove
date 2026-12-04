"""Tests for Academic Emperor History Agent."""

import pytest
from google.adk.agents import Agent
from google.adk.tools import AgentTool, google_search

from app.agent import (
    history_search_researcher,
    root_agent,
)


def test_subagent_configuration():
    """Verify history_search_researcher subagent configuration."""
    assert isinstance(history_search_researcher, Agent)
    assert history_search_researcher.name == "history_search_researcher"
    assert google_search in history_search_researcher.tools
    assert "Google Search" in history_search_researcher.description
    assert "primary source" in history_search_researcher.instruction.lower()


def test_root_agent_configuration():
    """Verify academic_emperor_historian root agent configuration."""
    assert isinstance(root_agent, Agent)
    assert root_agent.name == "academic_emperor_historian"

    # Verify AgentTool wrapping
    tool_names = [t.name if hasattr(t, "name") else str(t) for t in root_agent.tools]
    assert any("history_search_researcher" in name for name in tool_names)


def test_routing_and_academic_instructions():
    """Verify instructions contain academic perspective, uncertainty routing, and depth expansion."""
    instruction = root_agent.instruction.lower()

    # Academic & analytical point of view
    assert "academic" in instruction or "scholarly" in instruction
    assert "historiographical" in instruction or "institutional" in instruction

    # Routing triggers: uncertainty & short / insufficient depth
    assert "uncertainty" in instruction or "uncertain" in instruction or "disputed" in instruction
    assert "depth" in instruction or "brief" in instruction or "superficial" in instruction
