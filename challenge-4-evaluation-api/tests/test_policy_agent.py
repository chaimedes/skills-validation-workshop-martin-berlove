"""Unit and Integration Test Suite for Vanguard Scenic & Additive Policy Q&A Agent.

Tests ADK Agent, tools, and native google.adk.evaluation framework.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest
from app.knowledge_base import PolicyKnowledgeBase
from app.tools import (
    search_company_knowledge_base,
    get_policy_section,
    get_faq_item,
    list_policy_categories,
)
from app.agent import (
    root_agent,
    policy_qa_agent_v1,
    policy_qa_agent_v2,
)
from eval.eval_engine import ADKPolicyAgentEvaluator
from google.adk.evaluation.eval_set import EvalSet
from google.adk.evaluation.eval_case import EvalCase, Invocation
from google.adk.evaluation.eval_metrics import PrebuiltMetrics, EvalMetricResult
from google.adk.evaluation.eval_result import EvalCaseResult
from google.adk.evaluation.evaluator import EvalStatus
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService


def test_knowledge_base_loading():
    """Verify that PolicyKnowledgeBase correctly indexes all policy sections and FAQ items."""
    kb = PolicyKnowledgeBase()
    assert len(kb.policy_sections) >= 5
    assert len(kb.faq_items) >= 7
    assert len(kb.all_documents) >= 12

    section_titles = [s["title"] for s in kb.policy_sections]
    assert any("Intellectual Property" in t for t in section_titles)
    assert any("Safety, Fire Rating" in t for t in section_titles)
    assert any("Payment Terms" in t for t in section_titles)


def test_knowledge_base_search_accuracy():
    """Verify search functionality retrieves accurate chunks for specific queries."""
    kb = PolicyKnowledgeBase()

    # 1. Search for file formats
    results_format = kb.search("file formats accepted 3D printing")
    assert len(results_format) > 0
    assert ".stl" in results_format[0]["content"].lower()

    # 2. Search for flame retardant standards
    results_fire = kb.search("flame retardant UL 94 V-0 NFPA 701")
    assert len(results_fire) > 0
    top_fire = results_fire[0]
    assert "ul 94" in top_fire["content"].lower() or "flame" in top_fire["content"].lower()

    # 3. Search for IP policy
    results_ip = kb.search("client intellectual property ownership 100%")
    assert len(results_ip) > 0
    top_ip = results_ip[0]
    assert "ownership" in top_ip["content"].lower()


def test_tool_search_company_knowledge_base():
    """Verify search_company_knowledge_base ADK tool output format and results."""
    res = search_company_knowledge_base(query="rush production turnaround fees")
    assert res["status"] == "success"
    assert res["count"] > 0
    assert "results" in res
    assert "summary" in res
    assert any("rush" in r["content"].lower() for r in res["results"])


def test_tool_get_policy_section_valid_and_invalid():
    """Verify get_policy_section retrieves correct section by ID and handles invalid queries."""
    # Valid lookup by number
    res_sec2 = get_policy_section("2")
    assert res_sec2["status"] == "success"
    assert res_sec2["section_number"] == "2"
    assert "Intellectual Property" in res_sec2["title"]
    assert "100% ownership" in res_sec2["content"]

    # Valid lookup by title keyword
    res_sec5 = get_policy_section("Payment Terms")
    assert res_sec5["status"] == "success"
    assert res_sec5["section_number"] == "5"
    assert "50% deposit" in res_sec5["content"]

    # Invalid section
    res_invalid = get_policy_section("Section 99")
    assert res_invalid["status"] == "not_found"


def test_tool_get_faq_item():
    """Verify get_faq_item retrieves targeted FAQ items."""
    res_finish = get_faq_item("finish levels")
    assert res_finish["status"] == "success"
    assert "Raw Print" in res_finish["answer"]
    assert "Primed & Sanded" in res_finish["answer"]
    assert "Camera-Ready Scenic Finish" in res_finish["answer"]


def test_tool_list_policy_categories():
    """Verify list_policy_categories returns document ID and all categories."""
    cats = list_policy_categories()
    assert cats["status"] == "success"
    assert cats["document_id"] == "VSA-POL-2026-04"
    assert len(cats["policy_sections"]) >= 5
    assert len(cats["faq_categories"]) >= 3


def test_agent_configurations():
    """Verify that ADK Agent objects (v1, v2, root_agent) are properly configured."""
    assert policy_qa_agent_v1.name == "vsa_policy_agent_v1"
    assert len(policy_qa_agent_v1.tools) == 4

    assert policy_qa_agent_v2.name == "vsa_policy_agent_v2"
    assert len(policy_qa_agent_v2.tools) == 4
    assert "VSA-POL-2026-04" in policy_qa_agent_v2.instruction

    assert root_agent.name == "vsa_policy_agent_v2"
    tool_names = [t.__name__ if hasattr(t, "__name__") else t.name for t in root_agent.tools]
    assert "search_company_knowledge_base" in tool_names
    assert "get_policy_section" in tool_names
    assert "get_faq_item" in tool_names
    assert "list_policy_categories" in tool_names


def test_adk_eval_set_schema():
    """Verify that vsa_policy.evalset.json adheres to official ADK EvalSet schema."""
    eval_set_path = Path(__file__).resolve().parent.parent / "eval" / "vsa_policy.evalset.json"
    assert eval_set_path.exists()

    eval_set = EvalSet.model_validate_json(eval_set_path.read_text(encoding="utf-8"))
    assert eval_set.eval_set_id == "vsa_policy_eval_set"
    assert len(eval_set.eval_cases) == 12

    first_case = eval_set.eval_cases[0]
    assert isinstance(first_case, EvalCase)
    assert len(first_case.conversation) == 1
    assert isinstance(first_case.conversation[0], Invocation)
    assert first_case.conversation[0].user_content.role == "user"


def test_adk_evaluator_and_metric_results():
    """Verify ADKPolicyAgentEvaluator outputs valid ADK EvalCaseResult and PrebuiltMetrics."""
    evaluator = ADKPolicyAgentEvaluator()
    case_res = evaluator.evaluate_case(
        eval_case_id="case_01_file_formats",
        prompt_text="What 3D file formats do you accept for scenic printing?",
        expected_facts=[".STL, .OBJ, .STEP, and .FBX", ".STEP or native CAD files are preferred"],
        reference_answer="We accept .STL, .OBJ, .STEP, and .FBX.",
        category="Ordering & File Preparation",
        version="v2",
    )

    assert isinstance(case_res, EvalCaseResult)
    assert case_res.eval_id == "case_01_file_formats"
    assert case_res.final_eval_status == EvalStatus.PASSED

    metric_names = [m.metric_name for m in case_res.overall_eval_metric_results]
    assert PrebuiltMetrics.MULTI_TURN_TASK_SUCCESS_V1.value in metric_names
    assert PrebuiltMetrics.FINAL_RESPONSE_MATCH_V2.value in metric_names
    assert PrebuiltMetrics.RESPONSE_EVALUATION_SCORE.value in metric_names
    assert PrebuiltMetrics.TOOL_TRAJECTORY_AVG_SCORE.value in metric_names


@pytest.mark.asyncio
async def test_runner_initialization():
    """Verify that ADK Runner initializes with root_agent successfully."""
    session_service = InMemorySessionService()
    user_id = "vsa_test_user"
    session_id = "vsa_test_session"
    app_name = "vsa_policy_app"

    session = await session_service.create_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )
    assert session.id == session_id

    runner = Runner(agent=root_agent, app_name=app_name, session_service=session_service)
    assert runner.agent.name == "vsa_policy_agent_v2"
