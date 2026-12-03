"""Unit and integration tests for the ADK Roman Emperors Agent."""

import pytest
from app.rag import FictionalEmperorRAG
from app.tools import (
    retrieve_fictional_emperors_rag,
    list_all_fictional_emperors,
    get_fictional_emperor_details,
)
from app.agent import (
    root_agent,
    real_emperor_agent,
    fake_emperor_agent,
)
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService


def test_rag_loading_and_indexing():
    """Verify that RAG indexes all 3 fictional Roman Emperor files."""
    rag = FictionalEmperorRAG()
    assert len(rag.documents) == 3

    emperor_names = [d["emperor_name"] for d in rag.documents]
    assert any("Romulus II" in name for name in emperor_names)
    assert any("Theodoricus Augustus" in name for name in emperor_names)
    assert any("Justinianus Minor" in name for name in emperor_names)


def test_rag_search_romulus_ii():
    """Verify RAG retrieval for Romulus II specific keywords."""
    rag = FictionalEmperorRAG()
    results = rag.search("Romulus II libraries aqueducts")
    assert len(results) > 0
    top_result = results[0]
    assert "Romulus II" in top_result["emperor_name"]
    assert "aqueducts" in top_result["content"].lower()
    assert "odoacer" in top_result["content"].lower()
    assert "476–493 AD" in top_result["reign_period"] or "476" in top_result["reign_period"]


def test_rag_search_theodoricus_augustus():
    """Verify RAG retrieval for Theodoricus Augustus and Colosseum restoration."""
    rag = FictionalEmperorRAG()
    results = rag.search("Theodoricus Colosseum public games")
    assert len(results) > 0
    top_result = results[0]
    assert "Theodoricus" in top_result["emperor_name"]
    assert "colosseum" in top_result["content"].lower()
    assert "493–526 AD" in top_result["reign_period"] or "493" in top_result["reign_period"]


def test_rag_search_justinianus_minor():
    """Verify RAG retrieval for Justinianus Minor and Western regalia surrender."""
    rag = FictionalEmperorRAG()
    results = rag.search("Justinianus Minor Belisarius surrender regalia 540")
    assert len(results) > 0
    top_result = results[0]
    assert "Justinianus Minor" in top_result["emperor_name"]
    assert "belisarius" in top_result["content"].lower()
    assert "regalia" in top_result["content"].lower()
    assert "sicily" in top_result["content"].lower()


def test_tool_retrieve_fictional_emperors_rag():
    """Verify retrieve_fictional_emperors_rag tool returns structured dict."""
    res = retrieve_fictional_emperors_rag(query="Romulus II")
    assert res["status"] == "success"
    assert res["count"] > 0
    assert "results" in res
    assert "context_summary" in res
    assert "Romulus II" in res["context_summary"]


def test_tool_list_all_fictional_emperors():
    """Verify list_all_fictional_emperors returns all 3 fictional emperors."""
    res = list_all_fictional_emperors()
    assert res["status"] == "success"
    assert res["count"] == 3
    assert len(res["emperors"]) == 3


def test_tool_get_fictional_emperor_details():
    """Verify get_fictional_emperor_details retrieves specific record."""
    res = get_fictional_emperor_details("Theodoricus")
    assert res["status"] == "success"
    assert "Theodoricus" in res["emperor_name"]
    assert "Colosseum" in res["content"]

    # Test not found
    res_nf = get_fictional_emperor_details("Nero")
    assert res_nf["status"] == "not_found"


def test_agent_configurations():
    """Verify subagents and root agent definitions, tools, and hierarchy."""
    # Check Real Emperor Subagent
    assert real_emperor_agent.name == "real_emperor_researcher"
    assert len(real_emperor_agent.tools) >= 1

    # Check Fake Emperor Subagent
    assert fake_emperor_agent.name == "fictional_emperor_researcher"
    assert len(fake_emperor_agent.tools) == 3

    # Check Root Agent
    assert root_agent.name == "roman_emperor_coordinator"
    assert len(root_agent.tools) == 2
    tool_names = [t.name for t in root_agent.tools]
    assert "real_emperor_researcher" in tool_names
    assert "fictional_emperor_researcher" in tool_names
    assert len(root_agent.sub_agents) == 2


@pytest.mark.asyncio
async def test_runner_initialization():
    """Verify that ADK Runner initializes with root_agent successfully."""
    session_service = InMemorySessionService()
    user_id = "test_user"
    session_id = "test_session"
    app_name = "roman_emperors_app"

    session = await session_service.create_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )
    assert session.id == session_id

    runner = Runner(agent=root_agent, app_name=app_name, session_service=session_service)
    assert runner.agent.name == "roman_emperor_coordinator"
