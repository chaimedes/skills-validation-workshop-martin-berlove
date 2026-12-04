# Department of Snow Assistant (Alaska) — ADK Multi-Agent System

An enterprise-grade, centralized snow and ice operations assistant built with Google's **Agent Development Kit (ADK)** for the **State of Alaska Department of Transportation & Public Facilities (AK DOT&PF)**. The assistant assists state dispatchers, operations managers, and public information officers directly within their **Gemini Enterprise** workspace.

---

## 📸 Demonstration in Operation (Gemini Enterprise)

| Storm Status & Chemical Treatment Query | Snow Emergency Prioritization Policy Query |
| :---: | :---: |
| ![Gemini Enterprise Storm Status Query](./screen1.png) | ![Gemini Enterprise Snow Policy Query](./screen2.png) |
| *Live Gemini Enterprise session: Code Red blizzard conditions and chemical prescriptions* | *Live Gemini Enterprise session: Roadway priority levels and SOP escalation rules* |

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    User([💬 Operator in Gemini Enterprise Workspace]) <--> RootAgent[Department of Snow Assistant<br><code>department_of_snow_assistant</code>]
    
    subgraph Multi-Agent Subagent Hierarchy
        RootAgent --> DispatchAgent[Field Dispatch Specialist<br><code>field_dispatch_agent</code>]
        RootAgent --> RoadStatusAgent[Road Status Specialist<br><code>road_status_agent</code>]
        RootAgent --> ConditionAgent[Condition & Chemical Eval<br><code>condition_status_evaluation_agent</code>]
        RootAgent --> SearchAgent[Live Intelligence Search<br><code>live_search_agent</code>]
    end
    
    subgraph Live Grounding & Tool Interfaces
        DispatchAgent --> OSRM_MCP[OSRM Geospatial MCP Server<br><code>route, table, nearest, trip</code>]
        DispatchAgent --> RAG[Policy & SOP RAG Engine<br><code>AKDOT-SOP-SNOW / DISPATCH</code>]
        
        RoadStatusAgent --> AK_511[Alaska 511 Feed & RWIS MCP<br><code>get_alaska_511_status_tool</code>]
        RoadStatusAgent --> RWIS[RWIS Road Weather Sensors<br><code>get_rwis_road_weather_tool</code>]
        
        ConditionAgent --> RWIS
        ConditionAgent --> RAG
        
        SearchAgent --> GoogleSearch[(Google Search Grounding<br><code>google_search</code>)]
    end
```

---

## 🧠 Key Operational Capabilities & Criteria

1. **Policy & Process RAG Grounding**:
   - Official AK DOT&PF Level of Service Guidelines (`AKDOT-SOP-SNOW-2026-01`).
   - Priority 1 expressways (Seward, Glenn, Parks, Richardson Highways) vs. Priority 2/3/4 routes.
   - Pavement temperature chemical treatment matrix (>20°F salt brine, 0°F to 20°F MgCl2/CaCl2, <0°F 100% dry mineral aggregate sand).
   - Strict resource diversion prohibition rules (`AKDOT-SOP-DISPATCH-2026-02 Rule 3`).
2. **OSRM Geospatial Mapping (MCP)**:
   - `osrm_route`: Driving route distance, duration, turn steps across Alaska corridors.
   - `osrm_table`: N-by-M depot travel time matrix to determine closest dispatch origin.
   - `osrm_nearest`: Highway node coordinate snapping.
   - `osrm_trip`: Traveling Salesperson snow plow circuit optimization.
3. **Public Road Weather & 511 Feed (MCP)**:
   - Live RWIS telemetry: pavement surface temperature, subsurface temp, grip friction coefficient, wind gusts, snowfall accumulation rate.
   - Live 511 feed: closures (Thompson Pass MP 12-42), chain laws (Turnagain Pass MP 37-68), active plow notices.
4. **Google Search Tool**:
   - Live external intelligence on avalanche warnings, airport runway statuses at Ted Stevens International (ANC), and emergency declarations.
5. **Specialized Subagents**:
   - `field_dispatch_agent`: Asset allocation, fleet depot inventory, priority corridor enforcement, OSRM ETA calculation.
   - `road_status_agent`: Mountain pass closures, chain laws, 511 feeds, pavement friction.
   - `condition_status_evaluation_agent`: Storm codes (Green, Yellow, Orange, Red) and chemical/sand prescriptions.
   - `live_search_agent`: Live web search grounding.
6. **Storm Response Benchmark & Evaluation Report**:
   - Realistic storm dataset (`eval/storm_response.evalset.json`).
   - ADK evaluation engine generating `evaluation_report.md`.
7. **Gemini Enterprise Deployment**:
   - Native integration via `deploy.py` and `agents-cli publish gemini-enterprise`.

---

## 📂 Project Structure

```text
department_of_snow_assistant/
├── app/
│   ├── __init__.py                  # Package exports
│   ├── agent.py                     # Root agent & 4 subagents
│   ├── tools.py                     # ADK tool definitions
│   ├── rag.py                       # Grounded Policy & SOP RAG engine
│   ├── mcp_osrm_server.py           # OSRM MCP geospatial server
│   └── mcp_alaska_data_server.py    # Alaska RWIS & 511 data server
├── data/
│   └── policies/
│       ├── policy_snow_and_ice_control.txt
│       ├── dispatch_standard_operating_procedures.txt
│       └── public_communications_guidelines.txt
├── eval/
│   ├── storm_response.evalset.json  # Realistic Alaska storm evaluation scenarios
│   └── adk_eval_runner.py           # ADK evaluation engine
├── tests/
│   ├── conftest.py
│   └── test_snow_assistant.py       # Comprehensive pytest suite
├── deploy.py                        # Gemini Enterprise deployment script
├── main.py                          # Interactive CLI & Single-Turn Runner
├── evaluation_report.md             # Benchmark evaluation report
└── README.md
```

---

## 🚀 Execution & Verification

### 1. Run Unit & Integration Tests
```bash
./.venv/bin/pytest department_of_snow_assistant/tests -v
```

### 2. Run ADK Storm Benchmark Evaluation
```bash
./.venv/bin/python department_of_snow_assistant/eval/adk_eval_runner.py
```

### 3. Run Single Query
```bash
./.venv/bin/python department_of_snow_assistant/main.py "What is the road status and avalanche hazard in Thompson Pass?"
```

### 4. Deploy to Gemini Enterprise
```bash
./.venv/bin/python department_of_snow_assistant/deploy.py --dry-run
```
