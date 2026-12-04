"""ADK Tools for Department of Snow Assistant (Alaska).

Exposes RAG policy retrieval, OSRM MCP geospatial routing services,
Alaska RWIS / 511 public data feeds, and fleet management to ADK subagents.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Union

from app.rag import get_policy_rag_engine
from app.mcp_osrm_server import (
    osrm_route,
    osrm_table,
    osrm_nearest,
    osrm_trip,
)
from app.mcp_alaska_data_server import (
    get_rwis_road_conditions,
    get_alaska_511_road_status,
    get_maintenance_fleet_status,
)


def retrieve_department_policies(query: str, top_k: int = 4) -> str:
    """Retrieve grounded Alaska DOT&PF snow and ice maintenance policies, dispatch SOPs, and public communication rules.
    
    Args:
        query: Policy topic, route priority question, chemical treatment rule, chain law, or storm escalation question.
        top_k: Number of relevant policy sections to return. Default is 4.
        
    Returns:
        JSON string containing relevant document chunks with Document IDs, Section titles, and citations.
    """
    engine = get_policy_rag_engine()
    results = engine.retrieve(query, top_k=top_k)
    return json.dumps({
        "status": "success",
        "query": query,
        "results_count": len(results),
        "policy_chunks": results,
    }, indent=2)


def osrm_route_tool(origin: str, destination: str, steps: bool = True) -> str:
    """Calculate driving distance, travel duration, and route directions between Alaska depots and storm locations using OSRM.
    
    Args:
        origin: Departure depot or city (e.g. 'anchorage_depot', 'girdwood_depot', 'valdez_depot', 'palmer_depot', 'fairbanks_depot').
        destination: Target storm location or mountain pass (e.g. 'turnagain_pass', 'thompson_pass', 'seward', 'cantwell').
        steps: Whether to return detailed turn-by-turn driving steps. Default is True.
        
    Returns:
        JSON string containing route distance in miles/km, travel time in minutes/hours, highway corridor, and steps.
    """
    try:
        res = osrm_route(origin=origin, destination=destination, steps=steps)
        return json.dumps(res, indent=2)
    except Exception as e:
        return json.dumps({"code": "Error", "message": str(e)})


def osrm_table_matrix_tool(origins: List[str], destinations: List[str]) -> str:
    """Calculate distance and duration matrix between multiple maintenance depots and incident sites to determine closest dispatch unit.
    
    Args:
        origins: List of candidate maintenance depots (e.g. ['anchorage_depot', 'girdwood_depot', 'palmer_depot']).
        destinations: List of incident or road hazard locations (e.g. ['turnagain_pass', 'keystone_canyon']).
        
    Returns:
        JSON string with N-by-M matrix and optimal closest depot assignment for each destination.
    """
    try:
        res = osrm_table(origins=origins, destinations=destinations)
        return json.dumps(res, indent=2)
    except Exception as e:
        return json.dumps({"code": "Error", "message": str(e)})


def osrm_nearest_node_tool(coordinates: str) -> str:
    """Snap coordinates to the nearest Alaska highway node using OSRM Nearest service.
    
    Args:
        coordinates: Named location or 'longitude, latitude' string.
        
    Returns:
        JSON string with nearest highway segment name and distance to roadway.
    """
    try:
        res = osrm_nearest(coordinates=coordinates)
        return json.dumps(res, indent=2)
    except Exception as e:
        return json.dumps({"code": "Error", "message": str(e)})


def osrm_plow_trip_tool(waypoints: List[str], roundtrip: bool = True) -> str:
    """Optimize snow plow clearing circuits across multiple stops using OSRM Traveling Salesperson optimization.
    
    Args:
        waypoints: List of maintenance sectors or highway stops in the plow circuit.
        roundtrip: Whether the plow must return to its starting depot. Default is True.
        
    Returns:
        JSON string with optimized stop order, total circuit mileage, and total estimated duration.
    """
    try:
        res = osrm_trip(waypoints=waypoints, roundtrip=roundtrip)
        return json.dumps(res, indent=2)
    except Exception as e:
        return json.dumps({"code": "Error", "message": str(e)})


def get_rwis_road_weather_tool(location: str) -> str:
    """Query Road Weather Information System (RWIS) telemetry for pavement surface temperature, friction grip, and snowfall rates.
    
    Args:
        location: Sensor location ('turnagain_pass', 'thompson_pass', 'anchorage_bowl', 'palmer_glenn_hwy', 'fairbanks_parks_hwy').
        
    Returns:
        JSON string with surface temperature (°F), grip coefficient (0.10 to 0.85), wind gusts, and snow accumulation rate.
    """
    res = get_rwis_road_conditions(location_key=location)
    return json.dumps(res, indent=2)


def get_alaska_511_status_tool(corridor: str) -> str:
    """Query official Alaska 511 highway traffic conditions, road closures, chain laws, and driving condition ratings.
    
    Args:
        corridor: Highway corridor ('seward_highway', 'richardson_highway', 'glenn_highway', 'parks_highway').
        
    Returns:
        JSON string with active closures, chain restrictions, avalanche warnings, and driving conditions.
    """
    res = get_alaska_511_road_status(corridor_key=corridor)
    return json.dumps(res, indent=2)


def get_depot_fleet_status_tool(depot_name: str) -> str:
    """Query equipment availability (plows, graders, rotary blowers, liquid brine tankers) and material reserves at a maintenance depot.
    
    Args:
        depot_name: Maintenance depot ('anchorage_depot', 'girdwood_depot', 'valdez_depot', 'palmer_depot', 'fairbanks_depot').
        
    Returns:
        JSON string with vehicle inventory, active shift status, and chemical/aggregate storage levels.
    """
    res = get_maintenance_fleet_status(depot_key=depot_name)
    return json.dumps(res, indent=2)
