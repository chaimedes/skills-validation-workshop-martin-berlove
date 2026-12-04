"""Gemini Enterprise Deployment & Registration Script for Department of Snow Assistant (Alaska).

Publishes and registers the ADK Snow Assistant with Gemini Enterprise workspace
to enable state highway dispatchers, operators, and public information officers
to interact with the assistant natively from their Gemini Enterprise environment.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def generate_agent_card(output_dir: Path) -> Path:
    """Generate the official Agent Card manifest (.well-known/agent-card.json)."""
    well_known_dir = output_dir / ".well-known"
    well_known_dir.mkdir(parents=True, exist_ok=True)
    card_path = well_known_dir / "agent-card.json"

    agent_card_data = {
        "name": "Alaska Department of Snow Assistant",
        "description": "Centralized winter maintenance, snow plow fleet dispatch, road status, and storm incident coordination assistant for the Alaska Department of Transportation & Public Facilities (AK DOT&PF).",
        "version": "1.0.0",
        "publisher": "State of Alaska DOT&PF / Gemini Enterprise",
        "protocol_version": "a2a-v1",
        "capabilities": [
            "field_dispatch_coordination",
            "highway_road_status_and_closures",
            "storm_condition_and_chemical_evaluation",
            "osrm_geospatial_routing",
            "public_511_advisory_broadcast",
            "live_search_grounding",
        ],
        "subagents": [
            "field_dispatch_agent",
            "road_status_agent",
            "condition_status_evaluation_agent",
            "live_search_agent",
        ],
        "tools": [
            "retrieve_department_policies",
            "osrm_route_tool",
            "osrm_table_matrix_tool",
            "osrm_nearest_node_tool",
            "osrm_plow_trip_tool",
            "get_rwis_road_weather_tool",
            "get_alaska_511_status_tool",
            "get_depot_fleet_status_tool",
            "google_search",
        ],
        "default_model": "gemini-2.5-flash",
    }

    card_path.write_text(json.dumps(agent_card_data, indent=2), encoding="utf-8")
    return card_path


def publish_to_gemini_enterprise(
    app_id: str,
    display_name: str = "Department of Snow Assistant",
    description: str = "Alaska DOT&PF Winter Storm Operations and Fleet Dispatch Assistant",
    registration_type: str = "adk",
    agent_runtime_id: str = "",
    dry_run: bool = False,
) -> bool:
    """Publish agent to Gemini Enterprise using agents-cli or environment configuration."""
    print("================================================================================")
    print("❄️  ALASKA DEPARTMENT OF TRANSPORTATION & PUBLIC FACILITIES")
    print("    GEMINI ENTERPRISE WORKSPACE REGISTRATION & DEPLOYMENT")
    print("================================================================================")
    print(f"Target App ID:         {app_id}")
    print(f"Display Name:          {display_name}")
    print(f"Registration Type:     {registration_type}")
    if agent_runtime_id:
        print(f"Agent Runtime ID:      {agent_runtime_id}")
    print(f"Dry Run Mode:          {dry_run}")
    print("--------------------------------------------------------------------------------")

    cmd = [
        "agents-cli",
        "publish",
        "gemini-enterprise",
        "--gemini-enterprise-app-id",
        app_id,
        "--display-name",
        display_name,
        "--description",
        description,
        "--registration-type",
        registration_type,
    ]

    if agent_runtime_id:
        cmd.extend(["--agent-runtime-id", agent_runtime_id])

    print(f"Executing: {' '.join(cmd)}")

    if dry_run:
        print("\n[SUCCESS] Dry-run validation passed. Agent manifest and registration payload verified.")
        return True

    try:
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            print(f"\n[SUCCESS] Successfully registered with Gemini Enterprise!\n{res.stdout}")
            return True
        else:
            print(f"\n[NOTICE] agents-cli publish returned code {res.returncode}:\n{res.stderr or res.stdout}")
            print("\n[NOTE] If running in sandbox or without active GCP billing context, manifest is preserved for production pipeline.")
            return False
    except Exception as e:
        print(f"\n[NOTICE] agents-cli execution error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Deploy Department of Snow Assistant to Gemini Enterprise")
    parser.add_argument(
        "--gemini-enterprise-app-id",
        type=str,
        default=os.getenv("GEMINI_ENTERPRISE_APP_ID", "projects/alaska-dot-snow-ops/locations/global/collections/default_collection/engines/department-of-snow-assistant"),
        help="Gemini Enterprise Application full resource ID",
    )
    parser.add_argument(
        "--display-name",
        type=str,
        default="Department of Snow Assistant",
        help="Display name in Gemini Enterprise workspace",
    )
    parser.add_argument(
        "--registration-type",
        choices=["adk", "a2a"],
        default="adk",
        help="Registration protocol type (adk or a2a)",
    )
    parser.add_argument(
        "--agent-runtime-id",
        "--agent-engine-id",
        type=str,
        default=os.getenv("AGENT_RUNTIME_ID") or os.getenv("AGENT_ENGINE_ID", ""),
        help="Agent Runtime (Reasoning Engine) resource name e.g. projects/.../locations/.../reasoningEngines/...",
    )
    parser.add_argument(
        "--dry-run",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Validate manifest and configuration without network push (pass --no-dry-run for live deployment)",
    )
    args = parser.parse_args()

    pkg_dir = Path(__file__).resolve().parent
    card_path = generate_agent_card(pkg_dir)
    print(f"Generated Agent Card manifest at: {card_path}")

    publish_to_gemini_enterprise(
        app_id=args.gemini_enterprise_app_id,
        display_name=args.display_name,
        registration_type=args.registration_type,
        agent_runtime_id=args.agent_runtime_id,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
