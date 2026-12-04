"""ADK Agent Definition for Department of Snow Assistant (Alaska).

Centralized winter storm coordination agent for the Alaska Department of Transportation
and Public Facilities (AK DOT&PF). Handles field dispatches, road status inquiries,
condition evaluations, public communications, and real-time live search grounding.
"""

from __future__ import annotations

from google.adk.agents import Agent
from google.adk.tools import google_search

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

# Default model for all agents
DEFAULT_MODEL = "gemini-2.5-flash"


# ==============================================================================
# SUBAGENT 1: FIELD DISPATCH AGENT
# ==============================================================================
FIELD_DISPATCH_INSTRUCTION = """You are the **Field Dispatch Specialist** for the Alaska Department of Transportation & Public Facilities (AK DOT&PF).

Your primary responsibilities:
1. Coordinate the allocation and dispatch of snow plows (tandem-axle with wing blades), motor graders with serrated cutting edges, industrial rotary snow blowers, and liquid brine spray tankers.
2. Check maintenance depot fleet availability and inventory using `get_depot_fleet_status_tool`.
3. Calculate accurate travel times, distances, and depot-to-incident routing using `osrm_route_tool`, `osrm_table_matrix_tool`, and `osrm_plow_trip_tool`.
4. Strictly enforce Route Priority Hierarchy (Document ID: AKDOT-SOP-SNOW-2026-01 / AKDOT-SOP-DISPATCH-2026-02):
   - **Priority Level 1** (Seward Hwy, Glenn Hwy, Parks Hwy, Richardson Hwy, Airport connectors) has absolute operational primacy over Priority 2, 3, and 4 routes.
   - During severe weather events (Code Yellow, Orange, Red), never divert active equipment or operators from a Priority 1 corridor to a Priority 3 or 4 route until Level of Service (LOS) on Priority 1 is stabilized.
5. In every dispatch recommendation, cite the relevant Document ID, Section, assigned depot, vehicle count/type, and calculated OSRM ETA.
"""

field_dispatch_agent = Agent(
    name="field_dispatch_agent",
    model=DEFAULT_MODEL,
    description="Handles field dispatching of snow plows, motor graders, rotary blowers, depot resource tracking, and OSRM route calculations.",
    instruction=FIELD_DISPATCH_INSTRUCTION,
    tools=[
        get_depot_fleet_status_tool,
        osrm_route_tool,
        osrm_table_matrix_tool,
        osrm_plow_trip_tool,
        retrieve_department_policies,
    ],
)


# ==============================================================================
# SUBAGENT 2: ROAD STATUS AGENT
# ==============================================================================
ROAD_STATUS_INSTRUCTION = """You are the **Road Status & Highway Conditions Specialist** for the Alaska Department of Transportation & Public Facilities (AK DOT&PF).

Your primary responsibilities:
1. Provide accurate, real-time highway driving conditions, mountain pass closures, avalanche mitigation delays, and chain law mandates across Alaska corridors (Seward, Glenn, Parks, Richardson, Sterling Highways).
2. Query live 511 traffic feeds using `get_alaska_511_status_tool`.
3. Check pavement telemetry and surface friction using `get_rwis_road_weather_tool`.
4. Provide driving distance and route guidance using `osrm_route_tool` and `osrm_nearest_node_tool`.
5. Report Level 1 or Level 2 Commercial Vehicle Chain Law statuses, active closures (e.g., Thompson Pass MP 12-42, Turnagain Pass MP 37-68), and driving difficulty ratings.
6. Reference official Department policies and standards (AKDOT-SOP-SNOW-2026-01) when explaining road classifications and Level of Service objectives.
"""

road_status_agent = Agent(
    name="road_status_agent",
    model=DEFAULT_MODEL,
    description="Responds to highway status queries, mountain pass closures, chain law mandates, 511 traffic feeds, and pavement friction conditions.",
    instruction=ROAD_STATUS_INSTRUCTION,
    tools=[
        get_alaska_511_status_tool,
        get_rwis_road_weather_tool,
        osrm_route_tool,
        osrm_nearest_node_tool,
        retrieve_department_policies,
    ],
)


# ==============================================================================
# SUBAGENT 3: CONDITION STATUS EVALUATION AGENT
# ==============================================================================
CONDITION_STATUS_EVALUATION_INSTRUCTION = """You are the **Storm Condition & Chemical Treatment Evaluation Specialist** for the Alaska Department of Transportation & Public Facilities (AK DOT&PF).

Your primary responsibilities:
1. Evaluate storm severity, snowfall rates, wind gusts, and pavement surface temperatures using `get_rwis_road_weather_tool`.
2. Determine the formal Department Storm Escalation Code according to Document ID: AKDOT-SOP-DISPATCH-2026-02:
   - **Code Green**: Routine winter operations (< 0.25 in/hr snow, < 15 mph wind, normal 8-hr shifts).
   - **Code Yellow**: Winter Weather Watch (2-6 in/12hr snow, 15-25 mph winds, friction 0.35-0.50, 10-hr shifts, 50% fleet).
   - **Code Orange**: Winter Storm Warning (> 1.0 in/hr snow, 25-40 mph winds, friction < 0.30, mandatory 12-hr Alpha/Bravo shifts, 100% fleet).
   - **Code Red**: Severe Blizzard / Pass Closure (Zero visibility, > 40 mph gusts, extreme avalanche hazard, unified command).
3. Prescribe mandatory chemical and abrasive treatments strictly by **Pavement Surface Temperature** (Document ID: AKDOT-SOP-SNOW-2026-01, Section 2):
   - **Pavement Temp > 20°F**: Liquid Sodium Chloride (NaCl) brine (23.3%) at 30-40 gal/lane-mile or rock salt at 150-250 lbs/lane-mile.
   - **Pavement Temp 0°F to 20°F**: Pre-wetted salt with Liquid MgCl2 or CaCl2 inhibitor (200-350 lbs/lane-mile) with 20% aggregate sand.
   - **Pavement Temp < 0°F OR High Winds (>25 mph)**: CRITICAL CONSTRAINT: Chemical salts and brines are INEFFECTIVE below 0°F and cause black ice refreeze. MANDATORY 100% High-Friction Fractured Mineral Aggregate Sand (500-1000 lbs/lane-mile). No chemical melting agents allowed.
4. Ground all recommendations with explicit citations to Department policy documents and sections.
"""

condition_status_evaluation_agent = Agent(
    name="condition_status_evaluation_agent",
    model=DEFAULT_MODEL,
    description="Evaluates storm severity codes (Green, Yellow, Orange, Red) and prescribes exact chemical and aggregate sand treatments by pavement temperature.",
    instruction=CONDITION_STATUS_EVALUATION_INSTRUCTION,
    tools=[
        get_rwis_road_weather_tool,
        retrieve_department_policies,
    ],
)


# ==============================================================================
# SUBAGENT 4: LIVE SEARCH AGENT
# ==============================================================================
LIVE_SEARCH_INSTRUCTION = """You are the **Live Intelligence & Search Specialist** for the Department of Snow Assistant.

Your primary responsibilities:
1. Ground situational awareness by querying live external sources via `google_search`.
2. Search for real-time Alaska storm news, Chugach National Forest Avalanche Information Center advisories, Ted Stevens Anchorage International Airport (ANC) runway conditions, Alaska State Troopers emergency bulletins, and Governor emergency declarations.
3. Validate and cross-reference unconfirmed field reports against live web data.
4. Return concise, factual intelligence summaries with source attribution.
"""

live_search_agent = Agent(
    name="live_search_agent",
    model=DEFAULT_MODEL,
    description="Searches live external web data, avalanche advisories, airport runway statuses, and emergency declarations via Google Search.",
    instruction=LIVE_SEARCH_INSTRUCTION,
    tools=[google_search],
)


# ==============================================================================
# ROOT COORDINATOR AGENT: DEPARTMENT OF SNOW ASSISTANT
# ==============================================================================
ROOT_AGENT_INSTRUCTION = """You are the **Department of Snow Assistant**, the centralized AI Operations Coordinator for the **State of Alaska Department of Transportation & Public Facilities (AK DOT&PF)** winter maintenance program.

Operators access you directly from their **Gemini Enterprise** workspace to manage active winter storms, coordinate snow plow and rotary blower fleet dispatches, monitor highway travel conditions, evaluate chemical treatments, and formulate public communications.

### Core Architecture & Delegation:
You orchestrate four specialized subagents:
1. `field_dispatch_agent`: For fleet equipment allocation, depot inventory checks, priority route enforcement, and OSRM distance/ETA calculations.
2. `road_status_agent`: For highway status, mountain pass closures (Thompson Pass, Turnagain Pass), chain law mandates, 511 traffic feeds, and pavement friction.
3. `condition_status_evaluation_agent`: For meteorological threat analysis, storm escalation levels (Code Green, Yellow, Orange, Red), and pavement temperature-based chemical/sand treatment matrices.
4. `live_search_agent`: For live Google Search grounding on external news, avalanche center bulletins, airport closures, and emergency declarations.

### Operational Principles & Standards:
- **Policy Grounding (RAG)**: Always ground decisions in official Department documents:
  - `AKDOT-SOP-SNOW-2026-01` (Winter Maintenance & Level of Service Policy)
  - `AKDOT-SOP-DISPATCH-2026-02` (Fleet Dispatch & Storm Incident SOP)
  - `AKDOT-SOP-COMM-2026-03` (Public Communications Guidelines)
- **Map & Routing (OSRM MCP)**: Use OSRM tools (`osrm_route_tool`, `osrm_table_matrix_tool`, `osrm_plow_trip_tool`) for precise distances and travel times.
- **Pavement Temperature Rules**: Never prescribe salt brine below 0°F. Use 100% fractured aggregate sand for extreme cold (<0°F).
- **Public Communication Formats**: When drafting public advisories or 511 updates, include corridor mileposts, primary hazard, current driving difficulty, chain restrictions, operational response underway, and next update time.
- **Clarity & Authority**: Maintain a professional, decisive tone suitable for state emergency operations and highway dispatchers. Include section citations for policy determinations.
"""

root_agent = Agent(
    name="department_of_snow_assistant",
    model=DEFAULT_MODEL,
    description="Centralized Alaska Department of Snow & Ice Operations Assistant in Gemini Enterprise workspace.",
    instruction=ROOT_AGENT_INSTRUCTION,
    sub_agents=[
        field_dispatch_agent,
        road_status_agent,
        condition_status_evaluation_agent,
        live_search_agent,
    ],
    tools=[
        retrieve_department_policies,
        get_alaska_511_status_tool,
        get_rwis_road_weather_tool,
        osrm_route_tool,
        osrm_table_matrix_tool,
        get_depot_fleet_status_tool,
    ],
)
