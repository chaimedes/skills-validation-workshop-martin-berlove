"""Unit and Integration Tests for Department of Snow Assistant (Alaska).

Tests RAG engine, OSRM MCP geospatial server, Alaska RWIS / 511 data services,
ADK tool wrappers, agent configuration, and evaluation dataset validity.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from app.rag import DepartmentPolicyRAGEngine, get_policy_rag_engine
from app.mcp_osrm_server import (
    osrm_route,
    osrm_table,
    osrm_nearest,
    osrm_trip,
    resolve_coordinate,
    ALASKA_WAYPOINTS,
)
from app.mcp_alaska_data_server import (
    get_rwis_road_conditions,
    get_alaska_511_road_status,
    get_maintenance_fleet_status,
)
from app.tools import (
    retrieve_department_policies,
    osrm_route_tool,
    osrm_table_matrix_tool,
    osrm_nearest_node_tool,
    osrm_plow_trip_tool,
    get_rwis_road_weather_tool,
    get_alaska_511_status_tool,
    get_depot_fleet_status_tool,
)
from app.agent import (
    root_agent,
    field_dispatch_agent,
    road_status_agent,
    condition_status_evaluation_agent,
    live_search_agent,
)


# ==============================================================================
# 1. RAG ENGINE TESTS
# ==============================================================================
def test_rag_engine_loading_and_indexing():
    """Verify policy documents are parsed and indexed into chunks."""
    engine = get_policy_rag_engine()
    assert len(engine.chunks) > 0, "RAG engine should contain indexed policy chunks."
    
    doc_ids = {c.doc_id for c in engine.chunks}
    assert "AKDOT-SOP-SNOW-2026-01" in doc_ids or any("SNOW" in d for d in doc_ids)
    assert "AKDOT-SOP-DISPATCH-2026-02" in doc_ids or any("DISPATCH" in d for d in doc_ids)
    assert "AKDOT-SOP-COMM-2026-03" in doc_ids or any("COMM" in d for d in doc_ids)


def test_rag_retrieval_priority_and_temperature_queries():
    """Verify semantic/keyword retrieval retrieves correct policy rules."""
    engine = get_policy_rag_engine()
    
    # Priority Level 1 query
    results_p1 = engine.retrieve("Priority Level 1 Seward Highway expressway standard", top_k=2)
    assert len(results_p1) > 0
    assert "Priority" in results_p1[0]["content"]
    assert "Seward" in results_p1[0]["content"] or "Priority" in results_p1[0]["section"]

    # Sub-zero temperature constraint query
    results_temp = engine.retrieve("pavement temperature below 0 extreme cold aggregate sand salt prohibited", top_k=2)
    assert len(results_temp) > 0
    combined_content = " ".join([r["content"] for r in results_temp])
    assert "sand" in combined_content.lower() or "aggregate" in combined_content.lower()


# ==============================================================================
# 2. OSRM MCP GEOSPATIAL SERVER TESTS
# ==============================================================================
def test_osrm_waypoint_resolution():
    """Verify Alaska waypoint names resolve to geographic coordinates."""
    anchorage_coord = resolve_coordinate("anchorage_depot")
    assert isinstance(anchorage_coord, tuple)
    assert len(anchorage_coord) == 2
    assert -150.0 < anchorage_coord[0] < -149.0
    assert 61.0 < anchorage_coord[1] < 62.0


def test_osrm_route_calculation():
    """Verify OSRM route service calculates mileage, duration, and turn steps."""
    route_res = osrm_route(origin="girdwood_depot", destination="turnagain_pass")
    assert route_res["code"] == "Ok"
    assert route_res["distance_miles"] > 0
    assert route_res["duration_minutes"] > 0
    assert "Seward Highway" in route_res["highway_corridor"]
    assert len(route_res["steps"]) >= 2


def test_osrm_table_matrix():
    """Verify OSRM table service calculates distance/duration matrix and optimal depot."""
    origins = ["anchorage_depot", "girdwood_depot", "palmer_depot"]
    destinations = ["turnagain_pass"]
    table_res = osrm_table(origins=origins, destinations=destinations)
    
    assert table_res["code"] == "Ok"
    assert len(table_res["durations_matrix_minutes"]) == 3
    assert len(table_res["optimal_depot_assignments"]) == 1
    
    # Girdwood is closest to Turnagain Pass
    best = table_res["optimal_depot_assignments"][0]
    assert best["nearest_depot"] == "girdwood_depot"


def test_osrm_nearest_node():
    """Verify OSRM nearest service snaps coordinates to highway node."""
    nearest_res = osrm_nearest(coordinates=(-149.1917, 60.7917))
    assert nearest_res["code"] == "Ok"
    assert "snapped_node" in nearest_res


def test_osrm_plow_trip_optimization():
    """Verify OSRM trip service optimizes TSP plow circuits."""
    stops = ["anchorage_depot", "girdwood_depot", "turnagain_pass"]
    trip_res = osrm_trip(waypoints=stops, roundtrip=True)
    assert trip_res["code"] == "Ok"
    assert trip_res["total_circuit_miles"] > 0
    assert len(trip_res["optimized_sequence"]) == 4


# ==============================================================================
# 3. ALASKA RWIS & 511 DATA SERVER TESTS
# ==============================================================================
def test_rwis_road_weather_service():
    """Verify RWIS sensor returns temperature, friction, and precipitation telemetry."""
    rwis_turnagain = get_rwis_road_conditions("turnagain_pass")
    assert rwis_turnagain["status"] == "success"
    data = rwis_turnagain["data"]
    assert "pavement_surface_temp_f" in data
    assert "grip_friction_coefficient" in data
    assert data["pavement_surface_temp_f"] == 18.5


def test_alaska_511_road_status_service():
    """Verify 511 feed returns closures, chain law restrictions, and conditions."""
    feed_seward = get_alaska_511_road_status("seward_highway")
    assert feed_seward["status"] == "success"
    assert "Mandatory Chains" in feed_seward["data"]["active_restrictions"][0]

    feed_richardson = get_alaska_511_road_status("richardson_highway")
    assert feed_richardson["status"] == "success"
    assert "ROAD CLOSED" in feed_richardson["data"]["overall_status"]


def test_depot_fleet_status_service():
    """Verify maintenance depot fleet tracking returns equipment counts and storage."""
    fleet = get_maintenance_fleet_status("anchorage_depot")
    assert fleet["status"] == "success"
    assert fleet["data"]["available_tandem_plows"] == 14
    assert fleet["data"]["salt_brine_gallons_storage"] == 45000


# ==============================================================================
# 4. ADK TOOL WRAPPER TESTS
# ==============================================================================
def test_adk_tools_return_valid_json():
    """Verify ADK tool wrappers return valid JSON strings."""
    tools_to_test = [
        (retrieve_department_policies, {"query": "Seward highway priority"}),
        (osrm_route_tool, {"origin": "anchorage_depot", "destination": "palmer"}),
        (osrm_table_matrix_tool, {"origins": ["anchorage_depot"], "destinations": ["palmer"]}),
        (osrm_nearest_node_tool, {"coordinates": "anchorage_depot"}),
        (osrm_plow_trip_tool, {"waypoints": ["anchorage_depot", "palmer"]}),
        (get_rwis_road_weather_tool, {"location": "anchorage_bowl"}),
        (get_alaska_511_status_tool, {"corridor": "glenn_highway"}),
        (get_depot_fleet_status_tool, {"depot_name": "palmer_depot"}),
    ]

    for tool_func, kwargs in tools_to_test:
        res_str = tool_func(**kwargs)
        assert isinstance(res_str, str)
        parsed = json.loads(res_str)
        assert isinstance(parsed, dict)


# ==============================================================================
# 5. AGENT DEFINITIONS & MULTI-AGENT ARCHITECTURE TESTS
# ==============================================================================
def test_agent_hierarchy_and_subagents():
    """Verify root coordinator agent has all required subagents and tools configured."""
    assert root_agent.name == "department_of_snow_assistant"
    assert len(root_agent.sub_agents) == 4

    subagent_names = {sa.name for sa in root_agent.sub_agents}
    expected_subagents = {
        "field_dispatch_agent",
        "road_status_agent",
        "condition_status_evaluation_agent",
        "live_search_agent",
    }
    assert subagent_names == expected_subagents

    # Verify individual subagents
    assert field_dispatch_agent.name == "field_dispatch_agent"
    assert road_status_agent.name == "road_status_agent"
    assert condition_status_evaluation_agent.name == "condition_status_evaluation_agent"
    assert live_search_agent.name == "live_search_agent"


# ==============================================================================
# 6. EVALUATION DATASET SCHEMA TEST
# ==============================================================================
def test_eval_dataset_schema():
    """Verify evaluation dataset contains required storm benchmark scenarios."""
    eval_path = Path(__file__).resolve().parent.parent / "eval" / "storm_response.evalset.json"
    assert eval_path.exists()
    data = json.loads(eval_path.read_text(encoding="utf-8"))
    
    cases = data.get("eval_cases", [])
    assert len(cases) >= 6
    for c in cases:
        assert "eval_case_id" in c
        assert "scenario" in c
        assert "prompt" in c
        assert "expected_topics" in c
        assert "required_citations" in c
